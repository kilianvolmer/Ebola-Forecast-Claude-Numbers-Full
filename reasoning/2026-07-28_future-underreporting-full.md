# Reporting-delay / backfill nowcast — 2026 Bundibugyo EVD outbreak (DRC, Uganda)

**forecast_date:** 2026-07-28
**current_week_ending:** 2026-07-25 (MMWR-style epi week, Sun 2026-07-19 → Sat 2026-07-25)
**anchor_date:** DRC 2026-07-25 · Uganda 2026-07-21
**Output CSV:** `forecasts/future_underreporting/2026-07-28_full.csv` (36 rows = 18 per country)

> **What this is.** A nowcast of *recoverable* reporting delay for the **most recent week's
> occurrence cohort**: of the cases (deaths) that truly occurred in the week ending
> 2026-07-25, what fraction was **not** in that week's report, and how that missing mass
> arrives as **late reports** over the following four weeks. It is **not** a four-week count
> forecast, and it is **not** the permanent undercount — see §8.

---

## 1. Sources

### 1.1 Outbreak data — repository only (no current-outbreak figures taken from the web)

| File | Content used | Provenance |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily cumulative confirmed cases / confirmed deaths / recovered / suspected / suspected-in-isolation / suspected-under-investigation, 2026-05-14 → **2026-07-25** (67 daily rows) | INSP DRC sitreps, mirrored at `https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/` |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Confirms latest_date **2026-07-25**; latest values cases **3200**, deaths **1405**, recovered **571**, suspected 340, in isolation 773, under investigation **12010**. Latest report = **INSP SitRep N°72, 25-07-2026** (`https://insp.cd/sitrep-n072-mvb_25-07-2026/`) | same |
| `data/processed/outdated_INSP_reports.csv` | Log of INSP sitreps superseded by revised re-issues (3 entries; most recent moved **2026-07-28**, for the 2026-05-19 report) — direct in-repo evidence that published figures are revised retrospectively | same |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative confirmed cases, 2026-05-15 → **2026-07-21**; cumulative **20**; last day with a new case **2026-06-21** | Uganda MoH EVD dashboard |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Snapshot 2026-07-21: cumulative cases 20, deaths **2**, recoveries 18, current admissions **0**, active contacts under follow-up **0**, contacts listed 831, contacts completed 21-day follow-up 821, imported 15, local 5, persons tested **2482**, alerts 604 / verified 594 | same |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | `dashboard_as_of_date` = **2026-07-21**, `dashboard_updated_relative` = **"Updated 7 days ago"** | same |

No prior `reasoning/*_future-underreporting-full.md` or `forecasts/future_underreporting/*` existed
— this is the first run, so there is no prior of my own to update.

**One further in-repo input, for the permanent tail only:** the dedicated permanent-undercount
estimator's output for the same forecast date and the *same* anchor dates,
`forecasts/underreporting/2026-07-28_full.csv` and
`reasoning/2026-07-28_underreporting-full.md` (`quantity = underreporting_rate`):

| | permanent never-captured fraction | 50% | 90% |
|---|---|---|---|
| DRC cases | 0.406 | 0.334–0.477 | 0.223–0.575 |
| DRC deaths | 0.218 | 0.171–0.273 | 0.117–0.365 |
| Uganda cases | 0.128 | 0.075–0.197 | 0.028–0.321 |
| Uganda deaths | 0.101 | 0.052–0.177 | 0.018–0.334 |

These are adopted verbatim as this model's `w_never` (§4) so that `still_unreported_+4` is a
genuine bridge to that estimate rather than an independently invented number. Nothing else in
this nowcast is taken from it.

### 1.2 Method and delay-shape literature (web; accessed 2026-07-28)

Nowcasting / right-truncation method:

* Höhle M, an der Heiden M (2014). *Bayesian nowcasting during the STEC O104:H4 outbreak in
  Germany, 2011.* **Biometrics** 70(4):993–1002. doi:10.1111/biom.12194 —
  <https://pubmed.ncbi.nlm.nih.gov/24930473/>. Right-truncation of the reporting-delay
  distribution handled in a Bayesian framework.
* McGough SF, Johansson MA, Lipsitch M, Menzies NA (2020). *Nowcasting by Bayesian Smoothing.*
  **PLoS Comput Biol** 16(4):e1007735. doi:10.1371/journal.pcbi.1007735 —
  <https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1007735>.
  Delay-probability vector β_d over a reporting triangle (Dirichlet prior); occurred-but-not-
  yet-reported estimated as N_t = Σ_d n_{t,d}. **This is the structure adopted here**, with the
  β_d supplied from literature + in-repo calibration rather than learned from a triangle
  (the repo holds no triangle — see §7).
* `epinowcast` — <https://github.com/epinowcast/epinowcast>. Bayesian framework for nowcasting
  under reporting delays, right-truncation and incomplete ascertainment; motivates the
  explicit separation of a *delay* component from an *ascertainment* component used in §4.
* WHO Disease Outbreak News, Ebola DRC, 4 June 2020 —
  <https://www.who.int/emergencies/disease-outbreak-news/item/2020-DON278>: standard caveat
  *"Data in recent weeks are subject to delays in case confirmation and reporting, as well as
  ongoing data cleaning."*

EVD reporting-delay magnitudes (all DRC EVD unless noted):

| Source | Estimate |
|---|---|
| Akhmetzhanov AR, Lee H, Jung SM, Kayano T, Yuan B, Nishiura H (2019), **Epidemics**, doi:10.1016/j.epidem.2019.05.002, PMID 31080016 | North Kivu nowcast: onset→report **mean 11.6 d (95% CI 11.3–11.9)**, SD changing from **8.5 → 6.0 d** |
| Tariq A, Roosa K, Mizumoto K, Chowell G (2019), **Epidemics**, doi:10.1016/j.epidem.2019.01.003, PMID 30880169 | Reporting delay fell 81.1%: mean **17.4 wk (95% CI 13–24.1)** May 2018 → **3.3 wk (95% CI 2.7–4.2)** Sept 2018 |
| Mizumoto K, Tariq A, Roosa K, Kong J, Yan P, Chowell G (2019), **Euro Surveill** 24(42):1900588, doi:10.2807/1560-7917.ES.2019.24.42.1900588 | Reporting delay fell from mean **25.7 d (CI 17.4–36.0)** Feb 2019 to **11.02 d (CI 10.28–11.8)** Sept 2019 |
| WHO Ebola Response Team (2014), **NEJM** 371:1481–95, doi:10.1056/NEJMoa1411100 | Onset→hospitalisation **5.3 d → 4.3 d**; hospitalisation→death **4.2 ± 6.4 d** ⇒ onset→death **≈ 9 d** (used in the CFR cross-check, §5) |
| Keita M et al. (2021), **Emerg Infect Dis** 27(12):2988–98, doi:10.3201/eid2712.210290 | DRC EWARS: 194,768 alerts → 801 confirmed cases (0.4% yield); **52,240 community deaths** among alerts; ~92% of alerts failed the suspected-case definition because of *"a time lag of days between symptom onset … and the symptoms actually present during investigation"* |
| Dalziel BD et al. (2018), **PLoS NTD** 12(1):e0006161, doi:10.1371/journal.pntd.0006161 | Sierra Leone 2014–16 reporting **rates** by district: 0.27–0.68 (Oct 2014) rising to **0.96** (Western Area Urban, Jan 2015) and **≥0.83 in all districts** by Mar 2015; non-hospitalised / non-swabbed community deaths are the primary source of *permanent* loss |

### 1.3 Scripts

* `scripts/late_reporting_evidence.py` — increments, MMWR weekly aggregates, backlog-dump detection, pipeline stock.
* `scripts/late_reporting_nowcast.py` — the Monte-Carlo delay model that writes the CSV (200,000 draws, seed 20260728).
* `scripts/late_reporting_validate.py` — CFR cross-check, convolution fit and regularised deconvolution.
* `scripts/late_reporting_selfcheck.py` — CSV coherence / ordering / row-count checks.

---

## 2. Frame

* **Affected countries.** **DRC** — active, accelerating transmission. **Uganda** — included per
  scope as a cross-border affected country (5 of 20 cases were *local*, so this was not a
  medevac-only importation), but note in §6 that it has had **no confirmed case since
  2026-06-21**, four consecutive zero weeks, **0 active contacts** and **0 current admissions**;
  by a strict "active transmission" test Uganda would drop out. Its rows are therefore a
  *conditional-on-occurrence* delay profile for a cohort that is almost certainly zero.
* **Current week.** MMWR-style Sun–Sat week **2026-07-19 → 2026-07-25**. Chosen because it is a
  complete calendar week whose final day is exactly the DRC anchor, so no partial week has to
  be extrapolated. (ISO Mon–Sun week 30 would end 2026-07-26, one day past the last sitrep.)
* **Anchor.** DRC **2026-07-25** (SitRep N°72). Uganda **2026-07-21** (dashboard as-of). At
  forecast_date the DRC feed is 3 days stale and the Uganda feed 7 days stale; neither gap is
  filled from the web.
* **Occurrence definition.** Cases = **date of symptom onset**; deaths = **date of death**. This
  is the standard nowcasting convention (McGough et al. 2020) and is what makes the horizon-0
  number large: a case with onset on Sat 2026-07-25 has essentially no chance of being in the
  report dated 2026-07-25.
* **Horizons.** +1 = 2026-08-01, +2 = 2026-08-08, +3 = 2026-08-15, +4 = 2026-08-22.

---

## 3. Truncation and delay-shape evidence (arithmetic)

### 3.1 Weekly report-date totals, DRC (MMWR Sun–Sat)

| week ending | new confirmed cases | new confirmed deaths |
|---|---|---|
| 2026-06-13 | 267 | 90 |
| 2026-06-20 | 221 | 73 |
| 2026-06-27 | 271 | 106 |
| 2026-07-04 | 287 | 146 |
| 2026-07-11 | 365 | 196 |
| 2026-07-18 | 418 | 228 |
| **2026-07-25** | **856** (3200 − 2344) | **475** (1405 − 930) |

### 3.2 The backlog dump of 2026-07-22 — the single strongest signal

On Wed **2026-07-22** the cumulative series jumped in one day:

* cases 2536 → 2905 = **+369**, against a trailing 7-day **median of 63/day** ⇒ **5.86×**,
  **excess ≈ +306**;
* deaths 1033 → 1269 = **+236**, against a trailing median of **34/day** ⇒ **6.94×**,
  **excess ≈ +202**;
* cumulative apparent CFR jumped **0.407 → 0.437** on that single day.

An earlier, smaller dump on **2026-07-06**: cases +84 (2.00×, excess ≈ 42), deaths +59 (3.11×,
excess ≈ 40); and 2026-06-30: cases excess ≈ 36, deaths excess ≈ 25.

Over the four weeks ending 2026-06-28 → 2026-07-25:

* cases: identifiable batch excess **384 / 1926 reported = 20%**
* deaths: identifiable batch excess **267 / 1045 reported = 26%**

These are **lower bounds** on the late share: only *lumpy* backfill is visible in a report-date
series; diffuse late reports are indistinguishable from on-time ones.

### 3.3 Pipeline pressure and reporting-cadence evidence

* `national_suspected_cases_under_investigation`: **8382 (2026-07-13) → 12010 (2026-07-25)**,
  **+3628 (+43%) in 12 days** — a pending pool ~14× the week's confirmations, growing much
  faster than confirmations. Investigation/lab throughput is falling behind, which both
  lengthens the delay tail and guarantees a large recoverable backlog.
* `national_suspected_cases_in_isolation` flat at 722–780 over the same period, so the growth is
  in the *investigation* queue, not the isolation stock.
* Cumulative apparent CFR rose **0.354 (07-09) → 0.439 (07-25)**. In a *growing* epidemic with
  lagged deaths, a rising cumulative CFR is the signature of **death attribution catching up
  retrospectively** onto older case cohorts.
* Missing sitrep days (05-15/16, 06-12, 06-26, 06-28, 07-16) and no sitrep after 07-25 →
  publication itself is irregular; a data cut of ~1 day before the nominal report date is
  assumed (§4).
* `outdated_INSP_reports.csv` shows three sitreps superseded by revised re-issues — published
  numbers for a given date do get restated.

---

## 4. The delay PMF

Structure (per country × metric), over events that are **ever** reported:

> delay ~ (1 − w_slow) · Gamma(mean μ₁, CV c₁) + w_slow · Gamma(mean μ₂, CV c₂)

plus **w_never** = fraction of TRUE events *never* captured, and a **publication lag** L (days by
which a report's data cut precedes its nominal date). Onset days within the week are weighted by
the within-week growth r (so late-week onsets carry more mass, worsening truncation). Every
parameter is drawn (200,000 Monte-Carlo draws) so intervals reflect genuine delay uncertainty,
not just Poisson noise.

| | DRC cases | DRC deaths | Uganda cases | Uganda deaths |
|---|---|---|---|---|
| μ₁ (median, 90%) | 8.5 d (6.0–12.0) | 5.0 d (3.0–7.5) | 5.0 d (3.5–8.0) | 6.0 d (4.0–9.0) |
| c₁ | 0.65 | 0.70 | 0.60 | 0.60 |
| μ₂ (median, 90%) | 28 d (18–42) | 22 d (14–33) | 16 d (10–26) | 18 d (11–28) |
| c₂ | 0.50 | 0.55 | 0.60 | 0.60 |
| w_slow (mean, sd) | 0.24 (0.08) | 0.48 (0.10) | 0.12 (0.06) | 0.35 (0.10) |
| w_never (mean, sd) — *imported, §1.1* | 0.406 (0.107) | 0.218 (0.075) | 0.128 (0.089) | 0.101 (0.096) |
| publication lag L | U(0.5, 2.0) d | U(0.5, 2.0) d | mixture (§6) | mixture (§6) |
| within-week growth r | 1.22 (1.02–1.48) | 1.22 (1.02–1.48) | 1.00 (0.85–1.20) | 1.00 (0.85–1.20) |
| **implied mean delay** | **13.2 d (90% 9.5–18.8)** | **13.1 d (90% 8.8–20.1)** | **6.4 d (4.4–9.3)** | **10.2 d (7.1–15.2)** |

**Where the numbers come from.**

* μ₁ = 8.5 d for DRC cases is Akhmetzhanov et al.'s **11.6 d** onset→report shortened for the
  fact that INSP publishes **daily** (their estimate came from *weekly* WHO sitreps, so it
  carries up to a week of aggregation lag that does not apply here).
* μ₂ = 28 d and w_slow = 0.24 reproduce the observed batch behaviour: the identifiable dump
  share is **20%** of case reports (§3.2), and Tariq et al.'s mature-response mean of
  **3.3 weeks (23 d)** and Mizumoto et al.'s **25.7 d** mid-outbreak value set the location of
  the retrospective component. The resulting overall mean, **13.2 d**, sits inside the DRC
  literature band (11.0–25.7 d) at a point appropriate for an outbreak ~10 weeks old with a
  *growing* investigation backlog.
* **Deaths differ in shape, not much in mean.** The fast component (μ₁ = 5 d) is the death of an
  *already-confirmed* case in an ETC — the event is already inside the surveillance system, so
  it reaches the next daily sitrep quickly. The slow component (w_slow = 0.48, μ₂ = 22 d) is
  community death → safe-burial swab → lab → attribution → batch reconciliation, the pathway
  Dalziel et al. and Keita et al. identify as the dominant loss channel (52,240 community deaths
  among DRC EWARS alerts). Net effect: deaths have a **bigger head and a fatter tail** than
  cases — visible below as q₀ 0.107 vs 0.065 and q₃₊ 0.266 vs 0.223.
* **w_never is imported, not fitted** — Beta priors matched to the medians and 90% widths of
  `forecasts/underreporting/2026-07-28_full.csv` (§1.1). Dalziel et al.'s district reporting
  rates are the literature context for that estimate but do not set it here.

**Resulting weekly PMF** q_j = P(an occurrence-week event is first reported in report-week j),
at central parameters:

| j (weeks after occurrence week) | 0 | +1 | +2 | +3 | +4 | +5 |
|---|---|---|---|---|---|---|
| DRC **cases** q_j | 0.065 | 0.386 | 0.268 | 0.119 | 0.064 | 0.040 |
| DRC **deaths** q_j | 0.107 | 0.379 | 0.191 | 0.126 | 0.087 | 0.053 |

**Mapping to the reported quantities.** With C_k = median cumulative fraction of the week's
**true** events reported by the end of week +k (already including the (1 − w_never) factor):

* `unreported_this_week` (horizon 0) = 1 − C₀
* `late_report_fraction` (+k) = C_k − C_{k−1}
* `still_unreported_fraction` (+k) = 1 − C_k

Reading all three off the *same* median cumulative curve makes both coherence identities exact
at 3 dp and forces `still_unreported` to be non-increasing. Intervals are the Monte-Carlo
marginal quantiles (5/25/75/95%), widened only where needed to bracket the coherent median, and
clipped into (0.002, 0.995) to avoid 0.00/1.00 extremes.

---

## 5. Calibration checks (`scripts/late_reporting_validate.py`)

**(a) Resolved-outcome CFR pins the death delay relative to the case delay.**
From the 2026-07-25 sitrep, CFR among resolved outcomes = 1405 / (1405 + 571) = **0.711**.
Let M = Σ_j q_j r^(−j) be the steady-state reported/true multiplier. With an onset→death
interval of ~9 d (WHO ERT 2014) and weekly growth r, D_true(W) = CFR · C_true(W) / r^(9/7),
which requires **M_deaths = 0.691**. The chosen death PMF gives **M_deaths = 0.689**
(M_cases = 0.685). Turning it round: the observed report-date ratio 475/856 = 0.555 implies a
true occurrence ratio 0.555 × 0.685/0.689 = 0.552, hence CFR = 0.552 · r^(9/7) = **0.659**
(r = 1.147) to **0.714** (r = 1.22) — bracketing the independent 0.711. The case and death delay
models are mutually consistent with the observed CFR without being fitted to it.

**(b) Convolution fit reproduces the routine flow and isolates the dump.**
Fitting an exponential occurrence curve N_w = N₀ρ^w convolved with the case PMF to the ten
weekly report totals gives ρ = **1.147** and a predicted **555.6** for the week ending 2026-07-25
against **856** observed — a shortfall of **300**, essentially identical to the independently
measured 2026-07-22 dump excess of **306**. The smooth delay model explains the routine flow;
the unexplained residual *is* the batch backfill. That is a strong, independent confirmation
that the PMF shape is about right and that ~300 of this week's 856 belong to earlier cohorts.

**(c) Regularised deconvolution.** Non-negative deconvolution with a second-difference Tikhonov
penalty (λ = 0.05) returns a monotonically increasing occurrence curve (weekly growth decaying
1.34 → 1.11), no zero-pinned weeks, and the same terminal deficit. Unregularised NNLS oscillates
wildly — the inverse problem is ill-posed on 10 points, which is precisely why the PMF is
specified from literature and constrained by (a)–(b) rather than deconvolved.

---

## 6. Uganda specifics

Uganda's *epidemiological* delay is short: cases arise among traced contacts (831 contacts
listed, **821 completed 21-day follow-up**, 2482 persons tested, 594/604 alerts verified), so
onset→confirmation is ~5 d. The binding constraint is instead the **publication cut-off**: the
repo's source is the MoH dashboard, as-of **2026-07-21** — four days short of the week end — and
flagged "Updated 7 days ago". The dashboard posted a row for **every** day from 2026-05-24 to
2026-07-21 including all-zero days, so the pause is plausibly *endogenous* (no events to
publish) rather than a genuine 7-day pipeline. Modelled as a mixture: with probability **0.65** a
new confirmation triggers a prompt refresh (lag U(0.5, 1.5) d); otherwise the observed staleness
applies (lag U(3.0, 6.0) d). This bimodality is why Uganda's 50% and 90% intervals are much wider
than DRC's despite a shorter delay.

**Caveat on the cohort.** Last new confirmed case 2026-06-21; four consecutive zero weeks
(weeks ending 07-04, 07-11, 07-18, 07-25); 0 active contacts, 0 current admissions, 18/20
recovered, 2 deaths. The true current-week Uganda cohort is almost certainly **zero**, so the
Uganda rows are a conditional profile ("*if* a case/death occurred in the week ending
2026-07-25, what share would be missing from the 2026-07-21 snapshot"), not a claim that events
are being hidden. Implied late counts are ~0.

---

## 7. Results and implied counts

| country | metric | unreported_this_week (median) | 50% | 90% | late +1 / +2 / +3 / +4 | still +1 / +2 / +3 / +4 |
|---|---|---|---|---|---|---|
| DRC | cases | **0.962** | 0.945–0.975 | 0.913–0.988 | 0.226 / 0.159 / 0.072 / 0.039 | 0.736 / 0.577 / 0.505 / **0.466** |
| DRC | deaths | **0.915** | 0.887–0.939 | 0.838–0.966 | 0.294 / 0.151 / 0.098 / 0.065 | 0.621 / 0.470 / 0.372 / **0.307** |
| Uganda | cases | **0.882** | 0.814–0.979 | 0.727–0.995 | 0.509 / 0.186 / 0.045 / 0.017 | 0.373 / 0.187 / 0.142 / **0.125** |
| Uganda | deaths | **0.930** | 0.883–0.988 | 0.818–0.995 | 0.395 / 0.242 / 0.102 / 0.054 | 0.535 / 0.293 / 0.191 / **0.137** |

The **recoverable** share of the missing mass — Σ late(+1..+4) — is **0.496** (DRC cases),
**0.608** (DRC deaths), **0.757** (Uganda cases) and **0.793** (Uganda deaths) of the week's true
cohort. For DRC cases roughly half of what is missing today comes back within four weeks and
half does not; for deaths and for Uganda the recoverable share dominates.

Coherence holds exactly for all four: Σ late(+1..+4) + still(+4) = unreported_this_week, and
still(+k) = unreported − Σ_{j≤k} late(+j), with still non-increasing.

### Implied counts (context only — the CSV carries fractions)

The routine (non-dump) flow reported in the current week is **856 − 306 = 550 cases** and
**475 − 202 = 273 deaths**. Dividing by M and by (1 − w_never):

* **DRC cases:** N_true(week ending 2026-07-25) ≈ **1344** (550 / 0.685 / 0.598). Of these, only
  ~**51** were in the 2026-07-25 report; ~**304** arrive by 08-01, ~**214** by 08-08, ~**97** by
  08-15, ~**52** by 08-22; ~**626** still missing at +4, of which ~**541** permanently.
  So roughly **670 late case reports** attributable to this one week alone will surface in the
  INSP sitreps for the weeks ending 08-01 → 08-22, on top of those weeks' own on-time flow.
* **DRC deaths:** N_true ≈ **503** (273 / 0.689 / 0.788). ~**43** on time; late ~**148 / 76 / 49 /
  33** = about **306 late death reports** over the four weeks; ~**154** still missing at +4,
  ~**107** permanently.
  Cross-check on the true (not merely ascertained) cohort: the undercount estimator's benchmark
  CFR p_bench = 0.400 with a ~9 d onset-to-death shift predicts 0.400 × 1344 / 1.22^(9/7) =
  **415** true deaths for the week, against 503 here — 21% apart, acceptable for a chain of
  three independently-anchored estimates. (The resolved-outcome 0.711 of §5a is the CFR among
  **ascertained** cases and must not be applied to the true cohort.)
* **Uganda:** cohort ≈ 0 for both metrics; implied late counts ≈ 0.

**How fast each backfills.** Measured against the *recoverable* mass (Σ late(+1..+4)), DRC cases
recover **78%** of it within two weeks (0.226 + 0.159 = 0.385 of 0.496) — a 1–2-week lab catch-up
riding on a 3–4-week retrospective tail — but 0.466 of the cohort is still missing at +4, most of
it permanently. DRC deaths are slightly slower on the recoverable part (0.445 of 0.608 = **73%**
by +2) yet leave a *smaller* residual (0.307), because far fewer deaths than cases are permanently
lost. Uganda is fastest: cases recover **92%** of the recoverable mass by +2 (0.695 of 0.757),
deaths **80%**.

---

## 8. Recoverable delay vs permanent undercount — keep these separate

Everything above is **recoverable backfill**: cases and deaths that *will* be reported, just not
yet. It is a different quantity from the **permanent undercount** (events never captured at all),
which is estimated separately.

The bridge is `still_unreported_fraction` at **+4**, and it decomposes cleanly:

| | still_unreported_+4 | = permanent (imported) | + pipeline beyond +4 |
|---|---|---|---|
| DRC cases | **0.466** | 0.402 | 0.064 |
| DRC deaths | **0.307** | 0.212 | 0.095 |
| Uganda cases | **0.125** | 0.109 | 0.016 |
| Uganda deaths | **0.137** | 0.072 | 0.065 |

(the "permanent" column is the realised Monte-Carlo median of the imported Beta, marginally
different from the input medians of 0.406 / 0.218 / 0.128 / 0.101.)

The permanent column is **not estimated here** — it is the dedicated undercount estimator's
output (§1.1), imported so the two forecasts join up. In every case
`still_unreported_+4 > permanent`, as it must be: the residual at four weeks is the permanent
loss *plus* whatever is still in the pipeline. The complementary reading is the headline of this
file: of the DRC case cohort's missing 0.962, **0.496 is recoverable within four weeks** and
0.466 is not; for DRC deaths, 0.608 of the missing 0.915 is recoverable.

Two consequences worth flagging for whoever combines these outputs:

1. **Do not add the two files' numbers together.** `still_unreported_+4` already *contains* the
   permanent undercount; the marginal information this file adds over the undercount estimator
   is the 0.496 / 0.608 recoverable share and its weekly shape.
2. **Possible conservatism.** The undercount estimator derives its ρ by comparing the *current
   ledger* to a benchmark, so if any part of its gap is in fact pipeline rather than permanent
   loss, the permanent column here is too high and the recoverable share correspondingly too
   low. That is also why my implied true weekly case cohort (1344) sits above what their
   cumulative correction alone would give — mine adds the not-yet-reported pipeline on top.

---

## 9. Main uncertainties

1. **No reporting triangle.** The repo has report-date cumulative totals only — no line list,
   no onset dates, no revision history (`git log` shows a single commit for the data file). The
   delay PMF therefore cannot be *estimated*, only constrained (literature shape + §3 dump
   arithmetic + §5 checks). This is the single largest source of uncertainty and is why the 90%
   interval on DRC cases spans 0.913–0.988.
2. **Cohort definition.** Horizon 0 is large *because* the cohort is defined by onset/death date.
   Under a report-date reading ("what would a complete report for this week have shown"), the
   unreported fraction would be far smaller. The onset-based convention is deliberate and follows
   McGough et al. (2020) / Höhle & an der Heiden (2014).
3. **Growth rate.** r enters twice (within-week onset weighting; the multiplier M). The 1.02–1.48
   range is carried through, but the reported series is itself distorted by the dump, so r is
   only loosely identified (the convolution fit prefers 1.147; the dump-inclusive reading 1.22+).
4. **Is the 2026-07-22 dump recurring or one-off?** If it was a single data-cleaning
   reconciliation rather than a standing backlog process, the +2..+4 late fractions are
   overstated; if the 12,010-strong investigation queue keeps clearing in lumps, they are
   understated. Both readings sit inside the interval.
5. **Testing scale-up cuts both ways.** The investigation queue's +43% in 12 days accelerates
   catch-up (shortening μ₁) *and* surfaces older backlog (fattening the μ₂ tail). Both components
   are kept wide rather than picking a side.
6. **Uganda is conditional.** With a near-certainly-empty cohort, the Uganda numbers are driven
   by dashboard publication cadence, not by epidemiology, and the 0.65/0.35 refresh mixture is a
   judgement call — the widest single assumption in the file.
7. **Death attribution is the weakest-identified component.** w_slow = 0.48 for DRC deaths is
   pinned mainly by the CFR cross-check (§5a) and the dump's composition (236/369 = 0.64 deaths,
   vs the week's report-date ratio 0.555), not by any direct observation of community-death
   swabbing rates in this outbreak.
8. **Staleness at forecast_date.** DRC data are 3 days old and Uganda's 7 days old on 2026-07-28;
   by policy no web source was used to close either gap.
9. **Imported permanent tail.** `w_never` is a dependency, not an output. It is wide (DRC cases
   90% 0.223–0.575) and it dominates `still_unreported_+4`; if the undercount estimator is
   revised, this file's horizon-0 and still_+k values move with it, while the late_report
   fractions at +1..+4 scale roughly by (1 − w_never) and their *shape* does not change.
