# Turning-point / regime-change forecast — 2026 Bundibugyo EVD outbreak

**forecast_date:** 2026-08-04 (Tuesday)
**Output:** `forecasts/turning_points/2026-08-04_full.csv` (80 rows = 2 countries x 2 metrics x 5 events x 4 horizons)
**Prior:** `reasoning/2026-07-28_turning-point-forecast-full.md` + `forecasts/turning_points/2026-07-28_full.csv` — used as a prior and explicitly revised (§7), not copied.
**Scripts:**
- `scripts/turning_point_analysis_2026-08-04.py` — weekly aggregation, growth rates, Wallinga–Lipsitch R, Cori Rt, GGM deceleration parameter, change-point search, de-spike sensitivity
- `scripts/turning_point_confounders_2026-08-04.py` — recent-window change-point + F-test, Monte-Carlo on the weekly ratio, right-truncation sensitivity, confirmation-yield, regime-duration base rate, Uganda importation hazard
- `scripts/write_turning_point_forecast_2026-08-04.py` — CSV emission + coherence self-checks

This forecast estimates **P(the shape of the curve changes)** — a regime classification. It is **not** a forecast of case or death counts, of spillover, or of under-ascertainment.

---

## 1. Sources

### Outbreak figures — repository only (no web figures used)

| Item | File | Provenance |
|---|---|---|
| DRC daily cumulative confirmed cases / deaths / recovered / suspected / isolation / under-investigation | `data/processed/DRC_numerical_data_daily.csv` — 73 report days, 2026-05-14 → **2026-08-02** | INSP RDC national sitreps, mirrored via `INRB-UMIE/BDBV2026-Data`; see `data/processed/DRC_numerical_data_daily_metadata.json`. Anchor day is sitrep **N°80**, `https://insp.cd/sitrep-n080-mve-b_02-08-2026/` (PDF `https://insp.cd/wp-content/uploads/2026/08/SitRep_MVE_RDC_N_080_02-08-2026.pdf`), captured by the repo's INSP fallback path. |
| Uganda daily confirmed-case series | `data/processed/uganda/numerical_data_uganda_cases.csv` — 66 rows, 2026-05-15 → **2026-07-28** | Uganda MoH dashboard |
| Uganda snapshot (deaths, contacts, admissions, imported/local split, testing, screening) | `data/processed/uganda/numerical_data_uganda_numerical_values.csv` — rows dated 2026-07-21 and 2026-07-28 (values **identical**) | Uganda MoH dashboard; `numerical_data_uganda_metadata.json` gives `dashboard_as_of_date = 2026-07-28`, `dashboard_updated_relative = "Updated 7 days ago"` |
| Documented INSP sitrep supersessions (revision-risk evidence) | `data/processed/outdated_INSP_reports.csv` — 3 superseded reports (2026-06-01 N°18, 2026-07-02 N°49, 2026-05-19) | — |

Both series are national-authority sources (INSP RDC; Uganda MoH), so no WHO-vs-aggregator reconciliation was needed. The two countries keep **separate anchors** — different reporting systems (INSP daily sitrep vs MoH dashboard) must not be mixed onto a common date.

### Methods / parameters — from the literature (web), with citations

| Parameter / method | Value used | Source (accessed 2026-08-04) |
|---|---|---|
| EVD serial ≈ generation interval, gamma | mean 15.3 d, SD 9.3 d → shape a = 2.707, rate b = 0.1769 /d | WHO Ebola Response Team, *Ebola Virus Disease in West Africa — The First 9 Months*, NEJM 2014. https://www.nejm.org/doi/full/10.1056/NEJMoa1411100 |
| R from growth rate r, gamma GI: `R = (1 + r/b)^a` | applied to every r below | Wallinga & Lipsitch, Proc R Soc B 274:599–604 (2007). https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754 |
| Instantaneous Rt, renewal equation, Gamma(1,5) prior, 14-day sliding window | reported as "Cori Rt" | Cori et al., AJE 2013 (EpiEstim). https://mrc-ide.github.io/EpiEstim/articles/full_EpiEstim_vignette.html |
| **Generalized-growth model** `C'(t) = r·C(t)^p`; deceleration parameter **p** (p=1 exponential, 0<p<1 sub-exponential/polynomial, p≈0 linear); district-level EVD in West Africa had mean p = 0.59 (range 0.14–0.97) | fitted by Poisson-deviance grid search on the last 21 de-spiked days | Viboud, Simonsen & Chowell, *A generalized-growth model to characterize the early ascending phase of infectious disease outbreaks*, Epidemics 2016. https://www.sciencedirect.com/science/article/pii/S1755436516000037 ; https://pubmed.ncbi.nlm.nih.gov/27266847/ ; preprint https://arxiv.org/abs/1512.01389 |
| Change-point detection on surveillance growth rates (segmented regression / iterative sequential regression as an alternative to GAM second derivatives) | single-split binary segmentation on log(trailing-7-day incidence), min segment 10 d, RSS criterion + F-test | Eales et al., *Detecting changes in population trends in infection surveillance…*, https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7616874/ |
| Turning point = inflection of the cumulative curve; Rt crossing 1 as the formal marker; Richards-type wave/turning-point detection applied to EVD | conceptual framing of the four regimes | https://pmc.ncbi.nlm.nih.gov/articles/PMC4641704/ |
| Right-truncation / occurred-but-not-yet-reported must be corrected before reading a recent downturn | applied as an explicit sensitivity sweep (§3.5 C), not as a model | Höhle & an der Heiden, *Bayesian nowcasting during the STEC O104:H4 outbreak*, Biometrics 2014. https://pubmed.ncbi.nlm.nih.gov/24930473/ ; https://staff.math.su.se/hoehle/pubs/hoehle_anderheiden2014-preprint.pdf |
| WHO end-of-outbreak rule: 42 d (2 × 21-d max incubation) after the last case | applied to Uganda | https://academic.oup.com/aje/article/190/4/642/5922782 |
| Rt in EVD can fall fast once the response matures | qualitative prior | https://pmc.ncbi.nlm.nih.gov/articles/PMC4655090/ |

**Structural priors inherited from the 2026-07-28 run's literature review** (cited there, not re-verified this run): BDBV's two prior outbreaks were small and short (Uganda 2007–08 ≈ 149 cases; DRC Isiro 2012 = 38 confirmed) — https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3532309/ , https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4479598/ ; and Ervebo/rVSV-ZEBOV is *Zaire*-specific with unproven human cross-protection against Bundibugyo virus — https://cepi.net/bundibugyo-virus-what-it-and-what-it-not , https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3868506/ .

No current-outbreak *figures* were taken from the web. Every number below traces to `data/processed/`.

---

## 2. Framing

- **Affected countries (included): DRC, Uganda.**
- **DRC** — active, large-scale transmission, now decelerating. Included.
- **Uganda** — included as a *contained-but-not-closed* chain. It is **not** an excluded "single imported/recovered case": the MoH snapshot shows 20 cumulative confirmed with **15 imported and 5 local** plus 2 deaths, i.e. genuine onward domestic transmission occurred. The chain is quiescent (last new confirmed case 2026-06-21; 0 current admissions; 0 active contacts; 821/831 listed contacts completed 21-day follow-up). Critically, **2026-06-21 + 42 d = 2026-08-02**, so the WHO end-of-outbreak threshold was crossed **two days before `forecast_date`**. The repo contains no Uganda data after 2026-07-28, so a formal declaration can be neither confirmed nor assumed; the chain therefore still counts as an affected country, but at its lowest-ever risk state.
- **Excluded:** none. No other country appears in `data/processed/`.
- **Anchors:**
  - DRC — **2026-08-02**: 3,802 cumulative confirmed cases; 1,707 confirmed deaths (also 727 recovered; 707 suspects in isolation; 14,466 suspects under investigation).
  - Uganda — **2026-07-28**: 20 cumulative confirmed cases; 2 cumulative deaths; 18 recoveries.
- **Horizons** — week-ending day verified as **Sunday** in code: `forecast_date` 2026-08-04 is a Tuesday; 2026-08-02 (the DRC anchor) is a Sunday. The next four Sunday week-endings on/after `forecast_date`:

| horizon | horizon_date | days_from_anchor (DRC, 08-02) | days_from_anchor (Uganda, 07-28) |
|---|---|---|---|
| +1 | 2026-08-09 | 7 | 12 |
| +2 | 2026-08-16 | 14 | 19 |
| +3 | 2026-08-23 | 21 | 26 |
| +4 | 2026-08-30 | 28 | 33 |

The DRC anchor falls exactly on a week-ending, so the most recent DRC week (2026-07-27 → 08-02) is a complete reporting week (subject to revision).

Each horizon is a **point-in-time snapshot**: the regime at `horizon_date` versus the anchor trajectory. Paths that rise then fall back (or vice-versa) net to `plateau`. No monotonicity is imposed across +1→+4.

### 2.1 Operational definition of the four regimes (DRC)

`continued_trend` needs a reference trajectory. I take it as the **robust trailing-14-day de-spiked growth rate**, not the single most recent week (which is one noisy observation). For DRC cases that is r = **+0.019 /d ⇒ ×1.14 / week, R_WL = 1.32**; for deaths r = **+0.0087 /d ⇒ ×1.06 / week, R_WL = 1.14**. Then, in terms of the realised week-over-week ratio at the horizon endpoint:

| regime | operational band (cases) |
|---|---|
| `continued_trend` | ×1.05 – ×1.30 / week (the extrapolated path holds) |
| `plateau` | ×0.90 – ×1.05 / week (net flat) |
| `peak_decline` | < ×0.90 / week, sustained (clear peak passed) |
| `reacceleration` | > ×1.30 / week, sustained |

This matters because DRC's most recent week is *already* at ×0.98, i.e. the plateau has a head start relative to the 14-day reference.

---

## 3. DRC — evidence and arithmetic

### 3.1 What the prior run predicted, and what happened

The 2026-07-28 run identified the **2026-07-22 batch reclassification** (+369 cases / +236 deaths in one report day, 64% incremental CFR) as a reporting artifact and made a falsifiable call: *"the trailing-7 will fall by ~290 cases and ~200 deaths around 2026-07-29 — that is the artifact leaving the window, not a peak."*

Observed (raw, week-ending Sunday): cases **839 → 540** (−299); deaths **470 → 270** (−200). The prediction was essentially exact. **The raw curve's apparent 36% one-week collapse is the artifact unwinding and must not be read as a peak.**

The genuinely new information is that the **de-spiked** curve also flattened.

### 3.2 De-spiking, re-estimated on the fuller series

Local baseline around 2026-07-22 (4 report days before, 5 after): 80.4 cases/day and 39.8 deaths/day.
→ **excess ≈ 289 cases, ≈ 196 deaths** (prior run: 293 / 198 — stable).

### 3.3 Cases

Weekly new confirmed (week-ending Sunday), raw | de-spiked | de-spiked week-over-week:

```
wk end 2026-06-07   229 |  229   x1.060
wk end 2026-06-14   258 |  258   x1.127
wk end 2026-06-21   240 |  240   x0.930
wk end 2026-06-28   256 |  256   x1.065      <- 4-week June plateau, geo-mean x1.043
wk end 2026-07-05   321 |  321   x1.254
wk end 2026-07-12   339 |  339   x1.058
wk end 2026-07-19   460 |  460   x1.357
wk end 2026-07-26   839 |  550   x1.197      <- 4-week July growth, geo-mean x1.211
wk end 2026-08-02   540 |  540   x0.981      <- ANCHOR WEEK: flat
```

- **Trailing-14-day de-spiked:** 1,090 vs previous 1,090/799 → ratio **1.365**, r = **+0.0222 /d**, doubling 31 d, **R_WL = 1.38**.
- **Trailing-7-day de-spiked:** 540 vs 550 → ratio **0.981**, r = **−0.0027 /d**, **R_WL = 0.96**.
- **De-spiked Cori Rt (14-d) by week-ending:** 1.11 (06-28), 1.19, 1.24, 1.36, **1.51** (07-26), **1.36** (08-02) — the **first fall in five weeks**.
- **GGM deceleration parameter, last 21 de-spiked days: p = 0.47** — squarely sub-exponential/polynomial, inside the West-Africa district-level range (mean 0.59, range 0.14–0.97). An epidemic with p ≈ 0.5 does not sustain exponential growth; it bends by construction.
- **Change-point (post-2026-06-07 window, de-spiked, min segment 10 d):** the best single split is at **2026-06-19** (−0.0146 → +0.0234 /d, 55% RSS reduction, F = 32.0 on 2,52 df) — i.e. the statistically dominant break is still the *June→July acceleration*. Forcing the split at successive July dates shows the last segment's slope **decaying monotonically**: 07-10 → +0.0312/d (R 1.55), 07-13 → +0.0338 (R 1.61), 07-16 → +0.0266 (R 1.46), 07-19 → +0.0198 (R 1.33), 07-22 → +0.0139 (R 1.23). **The deceleration is real but is not yet a statistically established break** — one week of flat data cannot beat an F-test.
- **Monte-Carlo on the anchor week's ratio** (07-22 excess ~ U(200, 340), Poisson noise on both weekly totals, 40,000 draws): median **0.950**, 80% CI **[0.843, 1.076]**; **P(declining, <0.90) = 0.29**, **P(flat, 0.90–1.05) = 0.55**, **P(growing, 1.05–1.30) = 0.15**, **P(accelerating, ≥1.30) = 0.00**.

**Read: growth that has decelerated sharply and is now at the cusp of a plateau.** R has fallen from ≈1.5 to ≈1.3 (14-day) / ≈1.0 (7-day). This is a *soft inflection in progress*, not yet a peak.

### 3.4 Deaths

```
wk end 2026-06-28   112.5 | 112.5  x1.500
wk end 2026-07-05   141.5 | 141.5  x1.258
wk end 2026-07-12   198   | 198    x1.399
wk end 2026-07-19   248   | 248    x1.253
wk end 2026-07-26   470   | 274    x1.104
wk end 2026-08-02   270   | 270    x0.986      <- ANCHOR WEEK: flat
```

- **Trailing-14-day de-spiked:** ratio **1.219**, r = **+0.0142 /d**, **R_WL = 1.23**. Trailing-7-day: ratio **0.986**, r = −0.0020 /d, R_WL = 0.97.
- **De-spiked Cori Rt (14-d):** 1.50 (06-28), 1.59, 1.63, **1.65** (07-19), 1.53, **1.31** (08-02) — **two consecutive falls**, a steeper turn than cases.
- **GGM p = 0.23** on the last 21 de-spiked days — the death curve is close to *linear* accumulation (~39 deaths/day), the signature of a flattened epidemic feeding a fixed-throughput mortality pipeline.
- Forced change-point splits: last-segment slope 07-13 → +0.0193/d, 07-19 → +0.0088/d, 07-22 → **+0.0042/d (R 1.07)**.
- **Monte-Carlo** (excess ~ U(140, 250)): median **0.982**, 80% CI **[0.823, 1.199]**; P(declining) 0.28, P(flat) 0.38, **P(growing) 0.32**, P(accelerating) 0.03. Materially wider than for cases — the de-spike is a larger share of a smaller total.

**Read: steady growth, now decelerating, but with more residual upside than cases.** Deaths still carry **1,368 unresolved confirmed cases** (3,802 − 727 recovered − 1,707 deaths = 36% of all confirmations) against a **70.1% CFR among resolved** outcomes — a large stock of "banked" mortality that will continue to register even if incidence is flat. That is why `continued_trend` and `reacceleration` are held higher for deaths than for cases at short horizons.

Note the lag anomaly: deaths flattened **simultaneously** with cases rather than 1–3 weeks later. That is consistent with detection here being substantially death-driven (post-mortem/community-death swabbing), which compresses the case→death lag. The mandated "deaths change ≤ cases change" ordering is nevertheless honoured as a coherence constraint.

### 3.5 Confounders and leading indicators (anchor 2026-08-02)

| Indicator | Reading | Direction |
|---|---|---|
| **2026-07-22 batch** | confirmed artifact; unwound exactly as predicted. Raw weekly cases −299, deaths −200 | **The raw peak-and-decline is an artifact.** Do not read it as a turn. |
| **Suspected-case inflow/day** (column is mislabelled "cumulative"; 28/65 consecutive pairs decrease, so it is a point-in-time/daily count) | last 14 d mean **309.9**, log-slope **−0.0087 /d (×0.941/week)**; preceding 21 d slope **+0.0224 /d (×1.170/week)** | **Strongest independent evidence of a real turn.** The ascertainment-independent inflow has flipped from growth to mild decline. |
| **Suspected cases in isolation** (occupancy) | last 14 d mean **737.7**, slope **−0.0028 /d (×0.980/week)**; preceding 21 d **+0.0375 /d (×1.301/week)**. Last two values **690, 707** — the lowest since 2026-07-06 | Occupancy falling *below* its ~780 ceiling weakens the prior run's bed-saturation worry: this now looks like genuine demand reduction, not a censored ceiling. |
| **Suspects under investigation** (pending backlog) | 12,010 (07-25) → **14,466** (08-02); last-14-d slope **+0.0275 /d (×1.213/week)** | **The main upside risk.** A pipeline this large and still growing keeps mechanical confirmation pressure on for 1–2 weeks and makes another 07-22-style batch dump quite plausible. |
| **Confirmation yield** (new confirmed/day ÷ same-day suspects/day) | 0.177 (wk 07-12), 0.221 (07-19), 0.381 (07-26, spike), **0.248** (08-02) vs June baseline ~0.18–0.21 | Current-week yield is **above** baseline: flat confirmations are being produced from a flat/declining suspect inflow by processing harder. Reversion to ~0.20 would drop confirmations ~20% with no transmission change; further backlog clearance would push them up. **Two-sided.** |
| **Right truncation / revision** | anchor is 2 d before `forecast_date`; INSP demonstrably republishes sitreps (`outdated_INSP_reports.csv`: N°18, N°49, and the 05-19 report all superseded). Last three daily increments 69, 74, **54** — 08-02 is the lowest since 07-20 | **Sensitivity:** a +10% uplift on the last 3 days flips the weekly ratio 0.982 → 1.018; +20% → 1.053; +30% → 1.089. A modest upward revision erases the apparent flatness entirely. |
| **Missing report days** 05-15, 05-16, 06-12, 06-26, 06-28, 07-16, **07-28, 07-29** | increments spread evenly across each gap span; the 07-30 report covers 3 days (+245 cases = 81.7/d) and is *not* a dump | adds daily noise; weekly aggregation mitigates, but the anchor week contains 2 imputed days |
| **Outcome ascertainment** | recoveries **+18.8/day** (last 14 d) vs deaths ~**+38.9/day** de-spiked; 2,434/3,802 (64%) resolved; **CFR among resolved 70.1%**; naive CFR **44.9%** (was 43.9% on 07-25) | recoveries still register far slower than deaths → death backfill remains a live artifact mode, and the naive CFR is still drifting up |
| **Regime-duration base rate in this outbreak** | June: 4 consecutive flat weeks (geo-mean ×1.043). July: 4 consecutive growth/surge weeks (geo-mean ×1.211). The current soft turn is **1 week old** | Regimes here persist ~4 weeks. The July growth regime has just run its typical length — supporting a turn — but a 1-week-old signal is fragile. |

### 3.6 Balance of forces, DRC

**Toward a real turn (plateau → decline)**
- Four semi-independent indicators moved the same way in the same week: de-spiked confirmed incidence (×0.98), Cori Rt (1.51 → 1.36 cases; 1.65 → 1.53 → 1.31 deaths), suspect inflow (×1.17/wk → ×0.94/wk), isolation occupancy (×1.30/wk → ×0.98/wk, now below its ceiling).
- GGM p = 0.47 (cases) and 0.23 (deaths): the accumulation is polynomial, not exponential. Sub-exponential EVD growth is the empirical norm at sub-national scale (West Africa districts, mean p = 0.59).
- The July growth regime has run the ~4-week length that both prior regimes in this outbreak ran.
- Response maturation: EVD Rt has historically dropped quickly once case-finding, isolation and safe burials scale, and the surveillance apparatus here is visibly at scale (14,466 investigations, ~310 suspects/day triaged).

**Toward continued growth / re-acceleration**
- The robust 14-day de-spiked estimate is still **R ≈ 1.3–1.4**, comfortably above 1. One flat week does not overturn it; the change-point F-test does **not** yet support a recent break.
- Right-truncation: a +20% revision of the last three days restores growth (ratio 1.05).
- The 14,466-strong investigation backlog is still growing at ×1.21/week — mechanical confirmation pressure plus a real risk of another batch dump that would read as `reacceleration` in the *reported* curve.
- Confirmation yield is currently *above* baseline; if the flatness is partly triage rationing rather than fewer infections, true incidence is being masked.
- **No licensed Bundibugyo vaccine or therapeutic.** Ervebo/rVSV-ZEBOV is Zaire-specific with unproven human cross-protection, so the ring-vaccination lever that sharply truncated recent DRC *Zaire* outbreaks is absent — the classic engineered peak is less available here, and plateaus can be long.
- National aggregation hides geography: a national plateau can be one health zone peaking while another ignites.

**Net.** The single most likely state at +1 is a **plateau** (the anchor week already sits there and P(flat) in the Monte-Carlo is 0.55), but `continued_trend` remains substantial because of revision risk and a 14-day R still ≈ 1.35. Across +2→+4 the plateau mass migrates into `peak_decline` — with Rt trending down and p ≈ 0.5, an epidemic that has genuinely levelled off usually proceeds to decline within 2–4 weeks — while `reacceleration` stays flat at ~0.14–0.15 (backlog dumps, no vaccine brake, geographic spread). `plateau` therefore **peaks at +1 and falls thereafter**, which is the intended non-monotone, endpoint-comparison behaviour.

**DRC probabilities**

| metric | horizon | horizon_date | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|---|---|
| cases | +1 | 2026-08-09 | 0.38 | **0.35** | 0.12 | 0.15 | **0.62** |
| cases | +2 | 2026-08-16 | 0.33 | 0.33 | 0.19 | 0.15 | **0.67** |
| cases | +3 | 2026-08-23 | 0.30 | 0.29 | 0.26 | 0.15 | **0.70** |
| cases | +4 | 2026-08-30 | 0.29 | 0.25 | **0.32** | 0.14 | **0.71** |
| deaths | +1 | 2026-08-09 | **0.46** | 0.27 | 0.09 | 0.18 | **0.54** |
| deaths | +2 | 2026-08-16 | 0.38 | 0.29 | 0.16 | 0.17 | **0.62** |
| deaths | +3 | 2026-08-23 | 0.33 | 0.28 | 0.23 | 0.16 | **0.67** |
| deaths | +4 | 2026-08-30 | 0.31 | 0.25 | **0.29** | 0.15 | **0.69** |

Deaths carry lower `any_substantial_change` than cases at every horizon (lag constraint) but a *higher* `reacceleration` component at short horizons — justified by the 1,368 unresolved confirmations at a 70% resolved-CFR, the documented death-backfill artifact mode, and the Monte-Carlo P(growing) of 0.32 for deaths vs 0.15 for cases.

---

## 4. Uganda — evidence and arithmetic

### 4.1 State at anchor (2026-07-28)

- Cumulative confirmed **20**; deaths **2**; recoveries **18**; **current admissions 0**; **active contacts under follow-up 0**; 821 of 831 listed contacts completed 21-day follow-up.
- Days with new confirmed cases: 05-15 (1), 05-24 (3), 05-25 (2), 05-26 (1), 05-29 (2), 06-02 (6), 06-04 (1), 06-05 (3), **06-21 (1)**. Nothing since.
- Weekly new confirmed: 1, 3, 5, 10, 0, 1, then **five consecutive zero weeks** (week-endings 06-28 → 07-26).
- **37 days of zero incidence to the anchor; 44 days to `forecast_date`.**
- **06-21 + 21 d = 2026-07-12** (max incubation, long passed). **06-21 + 42 d = 2026-08-02** — the WHO end-of-outbreak threshold was **crossed two days before `forecast_date`**.
- Split **15 imported / 5 local** — importation from DRC is the dominant mechanism, not sustained domestic transmission.
- Surveillance still running: 604 alerts (594 verified), 2,482 persons tested, 5,465 travellers screened.
- The 2026-07-21 and 2026-07-28 snapshot rows are **byte-identical** and the metadata reports the dashboard as "Updated 7 days ago" — the MoH dashboard has effectively stopped changing, consistent with a wind-down, but it also means the anchor may be up to a week stale.

**Read: quiescent, past the formal closure threshold.** For a chain in this state the salient regime change is `reacceleration` (renewed sustained transmission), not plateau or peak.

### 4.2 Importation hazard arithmetic

- Overall: 15 imported cases over the 74-day series = 0.203/day, but importation is entirely front-loaded (nothing since 06-21).
- Quiescent-period-only estimate, Jeffreys posterior given **0 events in 44 days**: λ = 0.5/44 = **0.0114/day**, giving P(≥1 new confirmed case by) **0.055** (+1), **0.127** (+2), **0.194** (+3), **0.256** (+4).
- Two adjustments in opposite directions: (i) DRC weekly incidence (540/wk) is ~2.1× its early-June level, so absolute cross-border pressure is at its outbreak maximum — the Jeffreys figure is a **lower bound**; (ii) DRC has now *stopped accelerating*, so that pressure is no longer compounding, and Uganda's screening/alert posture is hardened.

Crucially, **P(≥1 case) ≠ P(reacceleration)**. Each horizon is an endpoint snapshot: a single imported case detected and contained inside the window nets to `plateau` (a low non-zero level) or even reverts to `continued_trend` (back at zero), and a blip that rises and is knocked down nets to `peak_decline`. Only a *sustained* renewed chain counts as `reacceleration`. So `any_substantial_change` is set close to but slightly under the Jeffreys cumulative hazard at later horizons, with a small uplift at +1 for the stale dashboard.

### 4.3 Balance of forces, Uganda

**Toward reacceleration**
- DRC incidence is at its all-time high in absolute terms (~77 cases/day); 15 of Uganda's 20 cases were imported; travel volumes are substantial (5,465 screened).
- 18 survivors — EVD persistence in immune-privileged sites has repeatedly seeded flare-ups months after apparent control in DRC and Guinea.
- No licensed BDBV vaccine to protect responders or rings.
- The dashboard is 7 days stale; a very recent event might not be in the repo.

**Toward continued quiescence**
- 44 days > 42-day WHO threshold with zero cases; the known chain is closed by the formal criterion.
- Zero active contacts, zero admissions, 821/831 follow-ups completed — no known live chain anywhere.
- Active alert-based surveillance and testing continue at scale, so the zeros are informative, not a reporting vacuum.
- DRC's own deceleration caps the growth of importation pressure.

**Net:** `continued_trend` (stay at zero, plausibly with formal closure inside the window) dominates and is *slightly stronger* than in the prior run, because one more clean week has elapsed and the 42-day mark has passed. Nothing is set to 0.00 — the epidemic next door is large, and Uganda has already imported 15 cases from it.

**Uganda probabilities**

| metric | horizon | horizon_date | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|---|---|
| cases | +1 | 2026-08-09 | 0.90 | 0.04 | 0.01 | 0.05 | **0.10** |
| cases | +2 | 2026-08-16 | 0.87 | 0.05 | 0.02 | 0.06 | **0.13** |
| cases | +3 | 2026-08-23 | 0.85 | 0.06 | 0.02 | 0.07 | **0.15** |
| cases | +4 | 2026-08-30 | 0.83 | 0.06 | 0.03 | 0.08 | **0.17** |
| deaths | +1 | 2026-08-09 | 0.95 | 0.02 | 0.01 | 0.02 | **0.05** |
| deaths | +2 | 2026-08-16 | 0.93 | 0.03 | 0.01 | 0.03 | **0.07** |
| deaths | +3 | 2026-08-23 | 0.92 | 0.03 | 0.01 | 0.04 | **0.08** |
| deaths | +4 | 2026-08-30 | 0.90 | 0.04 | 0.01 | 0.05 | **0.10** |

Uganda deaths are held well below Uganda cases: a death requires a new case first plus ~1–2 weeks to a fatal outcome, and Uganda's realised CFR is 2/20 = 10% (18 recoveries) versus DRC's 44.9%, reflecting early detection and supportive care.

---

## 5. Material revisions versus the 2026-07-28 prior

Comparing at **matched calendar dates** (the prior's +2/+3/+4 are this run's +1/+2/+3):

| date | metric | prior `any` | this run `any` | change | why |
|---|---|---|---|---|---|
| 2026-08-09 | DRC cases | 0.56 | **0.62** | +0.06 | de-spiked weekly turned ×1.20 → ×0.98; suspect inflow flipped to ×0.94/wk; Cori Rt fell for the first time in 5 weeks |
| 2026-08-16 | DRC cases | 0.63 | **0.67** | +0.04 | same, plus GGM p = 0.47 |
| 2026-08-23 | DRC cases | 0.67 | **0.70** | +0.03 | same |
| 2026-08-09 | DRC deaths | 0.45 | **0.54** | +0.09 | deaths Rt fell twice (1.65 → 1.53 → 1.31); GGM p = 0.23 (near-linear) |
| 2026-08-09 | Uganda cases | 0.13 | **0.10** | −0.03 | one further zero week; 42-day WHO threshold crossed 2026-08-02; still 0 active contacts |

**Composition also changed.** The prior had `plateau` as the dominant change at every horizon. This run has `plateau` dominant only at +1 and **`peak_decline` overtaking it by +3/+4** — because the soft inflection the prior treated as a *possibility* is now partly *observed*, and a levelled-off EVD epidemic with falling Rt usually proceeds to decline.

**The prior's central artifact call was vindicated and is retained**: the raw curve's −36% week is the 07-22 batch leaving the trailing window, not a peak. The prior also warned that flat isolation occupancy might be bed saturation; occupancy has now fallen *below* its ceiling (690, 707), which downgrades that worry and is one reason the turn is read as more genuine this week.

---

## 6. Leading indicators to watch

1. **Does the de-spiked weekly case count for week-ending 2026-08-09 come in below ~540?** Two consecutive flat-or-down de-spiked weeks would convert the soft inflection into an established plateau and, with Rt < 1.2, make `peak_decline` the modal regime at +3/+4.
2. **Revisions to 2026-07-31 / 08-01 / 08-02.** A +20% uplift on those three days alone restores ×1.05 weekly growth and would largely reverse this week's revision. Watch for superseded sitreps appearing in `outdated_INSP_reports.csv`.
3. **Suspects under investigation (14,466, ×1.21/week).** If this backlog plateaus or falls while confirmations stay flat, the pipeline is clearing → expect a further mechanical drop in confirmations independent of transmission. Continued ×1.2/week growth means another batch dump is likely.
4. **Confirmation yield (0.248 now vs ~0.20 baseline).** Reversion to baseline would cut confirmations ~20% with zero transmission change — the clearest way an artifact could masquerade as a peak.
5. **Isolation occupancy (690–707).** A break back above ~780 would mean the recent dip was slack, not decline; a sustained fall below ~650 would strongly corroborate a genuine turn.
6. **Recoveries vs deaths (18.8/day vs ~38.9/day; 1,368 unresolved).** Convergence would mechanically decelerate the death curve without any transmission change; continued divergence keeps death-backfill risk live.
7. **Uganda:** any single new confirmed case; any non-zero "active contacts under follow-up"; whether the dashboard resumes updating; and whether a formal end-of-outbreak declaration (eligible since 2026-08-02) is issued.

## 7. Key uncertainties

- **Is the DRC flattening real or right-truncation?** This is the central question and the sensitivity is tight: a +20% revision of three days flips the read. The probabilities sit deliberately between the de-spiked point estimate (plateau) and the robust 14-day estimate (R ≈ 1.35, still growing).
- **The turn is not yet statistically established.** The change-point F-test still puts the dominant break in June; one week of flat data cannot beat it. Confidence rests on the *concordance* of four weak signals, not on any one of them.
- **De-spike magnitude.** The Monte-Carlo already integrates over a U(200, 340) excess for cases; below ~250 the anchor week is a genuine decline, above ~300 it is genuine growth. The 80% CI on the weekly ratio, [0.84, 1.08], is the honest width.
- **Yield vs incidence is not separable from this file.** Flat confirmations from a falling suspect inflow at a rising yield is consistent both with fewer infections and with harder triage of a saturated pipeline.
- **Case→death lag may be near zero here** (70% CFR among resolved; death-driven confirmation). The mandated "deaths ≤ cases" ordering is applied as a coherence constraint; if detection is truly post-mortem-dominated, the death series could turn *simultaneously with* cases rather than after them.
- **National aggregation hides geography.** A national plateau can conceal one health zone peaking while another ignites; nothing in `data/processed/` resolves health-zone detail.
- **Uganda's zeros are almost certainly real** (2,482 tests, 594 verified alerts, 821 completed follow-ups), but the dashboard has not changed in 7 days, so a very recent event would not appear in the repo.
- Two-decimal rounding is applied after the coherence constraints, so all identities hold exactly at the ±0.01 tolerance.

## 8. Self-check (run by `scripts/write_turning_point_forecast_2026-08-04.py`)

- `continued_trend + any_substantial_change = 1` at every (country, metric, horizon) — **PASS**
- `any_substantial_change = plateau + peak_decline + reacceleration` (±0.01) — **PASS**
- all probabilities in [0,1] and strictly interior (no 0.00 / 1.00) — **PASS**
- deaths `any_substantial_change` ≤ cases `any_substantial_change` at every horizon, per country — **PASS** (DRC 0.54/0.62/0.67/0.69 ≤ 0.62/0.67/0.70/0.71; Uganda 0.05/0.07/0.08/0.10 ≤ 0.10/0.13/0.15/0.17)
- 40 rows per country, 80 total; header matches the required schema — **PASS**
- no monotonicity imposed across horizons — DRC `plateau` peaks at +1 and declines (0.35 → 0.25) while `peak_decline` rises (0.12 → 0.32), and DRC deaths `reacceleration` declines (0.18 → 0.15); each value is an endpoint comparison against the anchor trajectory
- every figure traces to `data/processed/`; every imported method/parameter carries a URL in §1
