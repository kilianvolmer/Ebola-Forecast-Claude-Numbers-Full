# Four-week-ahead count forecast — 2026 Bundibugyo EVD outbreak (DRC + Uganda)

**forecast_date:** 2026-09-15 (Tuesday — verified in code: `FORECAST_DATE.weekday() == 1`)
**Output CSV:** `forecasts/numbers/2026-09-15_full.csv` — 32 rows = 2 countries × 2 metrics × 2 types × 4 horizons
**Scripts (all in `scripts/`):**

- `numbers_forecast_diagnostics_2026-09-15.py` — integrity screen of the DRC ledger, daily/weekly increment
  tables, outlier scan, Sunday-ending weekly totals, exact 7-day windows, deaths-lag, CFR and
  resolution-accounting reads, Uganda staleness screen
- `numbers_forecast_growth_2026-09-15.py` — interval-censored quasi-Poisson log-linear growth fits over nine
  window lengths for both metrics, leave-one-out robustness at three window lengths, inverse-variance
  pooling, day-of-week screen, weekly overdispersion → `k_day`, deaths-vs-cases lag scan
- `numbers_forecast_backtest_2026-09-15.py` — scores every prior `forecasts/numbers/*_full.csv` against the
  realised ledger (increment error, 50%/90% coverage), plus a **partial-window** score of the 2026-09-08
  round, whose +1 horizon (2026-09-13) is one day past the ledger head
- `numbers_forecast_2026-09-15.py` — the 200,000-draw Monte-Carlo (seed 20260915) for both countries
- `numbers_forecast_emit_2026-09-15.py` — quantile extraction and CSV emission
- `numbers_forecast_selfcheck_2026-09-15.py` — an **independent** validator that re-derives both anchors from
  `data/processed/` by its own rules and checks 334 structural constraints against the emitted CSV alone
  (it does not import the forecast script or the simulation). **All 334 pass.**

**Target.** *Reported* **confirmed** cumulative cases and deaths — the `national_cumulative_confirmed_cases`
and `national_cumulative_confirmed_deaths` series for DRC, and `cumulative_confirmed_cases` /
`cumulative_deaths` for Uganda — and the weekly increments, as they will stand in the national reporting feeds
at each horizon date. Suspected cases and suspected deaths are in the DRC feed and are **excluded** from the
target (they enter only as an upside argument, §4.3). This is a forecast of **reported counts only**. It is
not a forecast of curve-shape change (`forecasts/turning_points/`), of cross-border spillover
(`forecasts/spread/`), or of true burden net of under-ascertainment (`forecasts/underreporting/`).

**Prior.** `reasoning/2026-09-08_numbers-forecast-full.md` + `forecasts/numbers/2026-09-08_full.csv` were read
as a prior and back-tested (§3). The architecture is retained in outline — damped growth, four-regime
Monte-Carlo ensemble, Jeffreys importation hazard for Uganda — and **four things change materially, none
copied**:

1. **The centre moves up, not down.** The prior forecast a plateau with a −1.7%/week drift. The week that has
   since reported came in **above** it: 596 confirmed cases and **300** confirmed deaths in the exact week
   2026-09-05 → 09-12, against pro-rata medians of 556 and 252 (+7.1% and **+19.0%**, §3). The adopted growth
   centre moves from −0.0025/day to **+0.0010/day (+0.70%/week)** and the level from 80.43 to
   **85.14 cases/day**.
2. **The prior's death-decline read is materially weakened and is shrunk accordingly.** Last week the
   28-day interval-censored death fit read −0.0163/day and the weekly deaths/cases ratio fell at −0.0432/week
   (t = −3.6). With the 09-12 week added, the 28-day death fit is **−0.0037/day** (not significant), the
   21-day fit is *positive*, and the ratio slope halves to **−0.0166/week** (t = −2.9 on six points). ρ₀ rises
   from 0.434 to **0.478** and the ratio slope from −0.020 to **−0.008/week** (§4.4).
3. **Regime weights shift toward the upside.** plateau 0.38 → **0.40**, decline onset 0.30 → **0.22**,
   rapid control 0.07 → **0.06**, resurgence 0.25 → **0.32**, on the strength of three consecutive rising
   weekly case totals (527 → 563 → 596) and 21/24-day case fits that are now nominally significant (§4.2).
4. **The bands are held open against data that argue for narrowing them.** Both noise inputs moved *down* this
   week — the weekly overdispersion of the case totals about the fitted trend fell from log-sd 0.093 to
   **0.0745**, and the spread across the five independent level estimates tightened from ±7% to **±4.5%**.
   Following either down would have produced a visibly narrower forecast. Instead `LEVEL_LOGSD` goes
   0.075 → **0.085** and `k_day` is set to **20** rather than the 37 the new overdispersion estimate implies,
   which holds the relative band width at essentially the prior's (90%-band on the +1 increment: 78–140% last
   week, **77–138%** here) rather than letting it shrink. The warrant is §3's coverage record, not this week's
   variance estimates.

---

## 1. Sources

### 1.1 Outbreak figures — repository only

| Item | File | Provenance / head |
|---|---|---|
| DRC daily cumulative confirmed cases / deaths / recovered / suspected / isolation / under-investigation, **2026-05-14 → 2026-09-12** (114 rows; 113 with cases and 113 with deaths) | `data/processed/DRC_numerical_data_daily.csv` | INSP RDC daily SitReps. `DRC_numerical_data_daily_metadata.json` names the authoritative GitHub mirror `https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/`, whose head for cases / deaths / recovered / isolation is **2026-09-10 → 7,022 / 3,398 / 1,671 / 837**. The last two ledger days come from the INSP SitRep parser (below). |
| Uganda daily new/cumulative confirmed cases, 2026-05-15 → **2026-07-28** (66 rows) — **byte-identical for a seventh consecutive week**, md5 `9a836659afc9253d71abd0bc4ca76fe6`; last touched by the 2026-08-04 sync | `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda MoH dashboard |
| Uganda snapshot at 2026-07-21 and **2026-07-28**: cumulative confirmed 20, cumulative deaths 2, recoveries 18, current admissions 0, active contacts under follow-up 0, 821/831 contacts completed 21-day follow-up, 604 alerts (594 verified), 3,525 persons tested, 5,465 travellers screened, **15 imported / 5 local** | `data/processed/uganda/numerical_data_uganda_numerical_values.csv`, `numerical_data_uganda_metadata.json` | Uganda MoH dashboard |
| Evidence that INSP SitReps get revised/superseded | `data/processed/outdated_INSP_reports.csv` (3 supersessions) | — |

Both feeds are **national-authority** sources (INSP RDC; Uganda MoH), so no WHO-vs-aggregator reconciliation
was required and none was performed. Anchors are kept **per country** and never mixed.
**No current-outbreak figure in this document or in the CSV comes from the web.**

*Provenance of the two newest ledger days.* The mirror head is 2026-09-10; 2026-09-11 and 2026-09-12 are
supplied by the INSP-website parser (`insp_gap_fallbacks` / `insp_fallback` in the metadata) from

- **2026-09-11** — SitRep #120, `https://insp.cd/sitrep-n120-mvebdb-11-09-2026/` → **7,113 / 3,437**
  (only the two confirmed columns were found in the grid);
- **2026-09-12** — SitRep #121, `https://insp.cd/sitrep-n121-mvebdb-12-09-2026/` → **7,200 / 3,475**.

*Same-date source conflicts inside the DRC feed.* Unchanged from last week: the pipeline still prefers the
parser at exactly two dates (`"parser_preferred_dates": ["2026-08-08", "2026-08-25"]`) — 2026-08-08
(SitRep #86, `https://insp.cd/sitrep-n086-mvebdb-08-08-2026/`, **4,294 / 1,960**, correcting a one-day
mislabel in the mirror) and 2026-08-25 (SitRep #103, `https://insp.cd/sitrep-n103-mvebdb-25-08-2026/`,
**5,713 / 2,744**, an 11-death difference with no effect on any weekly total used here). Both resolutions were
confirmed out-of-sample last week and neither has moved since.

### 1.2 Data-quality screen — a clean append, and one mis-parse the pipeline caught

`git diff 7c8c7d7 1026b30 -- data/processed/DRC_numerical_data_daily.csv` is a **pure append of seven rows**
(2026-09-06 … 2026-09-12) with **zero back-revisions to any earlier date**. This is the cleanest sync of the
seven rounds: last week 13 of 100 common dates changed, this week none did. The label-repair machinery stays
retired.

One thing the pipeline got right and is worth recording, because it is the only blemish on the new rows. The
SitRep #121 parse returned `national_cumulative_recovered_cases = "7"` alongside the correct 7,200 / 3,475.
Seven would have been a catastrophic monotonicity break against 1,671 at 09-10; the value is **not** in
`data/processed/DRC_numerical_data_daily.csv` (the recovered column is blank at both 09-11 and 09-12) and the
recovered head therefore stays **1,671 at 2026-09-10**. Confirmed cases and confirmed deaths — the only two
columns this forecast targets — are unaffected.

**Integrity of the current ledger** (`numbers_forecast_diagnostics_2026-09-15.py`, §A):

* cases n = 113, deaths n = 113, recovered n = 95 — **zero monotonicity violations on all three**;
* **no row with deaths > cases** and **no row with recovered > cases**;
* **every calendar day from 2026-08-08 to 2026-09-12 carries a cases and a deaths figure**, with no hole, and
  only two multi-day gap-steps remain anywhere in the last 45 days (07-27 → 07-30 and 08-04 → 08-06). Those
  are bounded at both ends by reported cumulatives, so no incidence is missing from them, only the daily
  resolution — handled exactly by the interval-censored fit (§4.2).

**Outlier / backlog-dump scan** (step rate > 3× the ±4-day local median rate **and** excess > 100, run on the
whole 121-day record): exactly **one** flag, **2026-07-22** (+369 cases / +236 deaths against local medians
77.0 / 37.0; within-step ratio 236/369 = 0.640). It is kept in the anchor — the anchor is the *reported*
figure — and excluded from every growth and ratio estimate. **52 dump-free days** have now passed.

**Right-truncation.** The ledger head is 2026-09-12 and `forecast_date` is 2026-09-15, so the three days
2026-09-13 … 09-15 have already elapsed but are not yet in the feed. As last week, there is **no post-anchor
observation to condition on and no floor**: those three days sit inside the +1 window and are modelled, not
observed. The +1 band (−23%/+38% on the increment) reflects that.

**Staleness of the non-target columns.** `national_suspected_cases_under_investigation` last reported
2026-08-05 (**38 days stale**) and `national_cumulative_suspected_cases` 2026-08-08 (**35 days stale**).
`national_suspected_cases_in_isolation` is current to 2026-09-10 and has held at **813–869 across the last
nine readings**. See §4.3 and §8 item 4.

### 1.3 Method / parameter sources — web only, no outbreak counts taken

All accessed **2026-09-15**. Nothing below contributes a current-outbreak number.

| # | Source | What is used |
|---|---|---|
| M1 | Chowell G, Dahal S, Tariq A, Roosa K, Hyman JM, Luo R, *An ensemble n-sub-epidemic modeling framework for short-term forecasting epidemic trajectories*, PLOS Comput Biol 18(10):e1010602, 2022 — https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1010602 | The principle that an epidemic trajectory is best forecast as an **ensemble over plausible shapes — plateaus, resurgences, waves** — rather than one fitted curve, and that ensembles over more top-ranking sub-models forecast better than a single model or ARIMA. §5's four-regime growth mixture is a coarse, explicit version of this. |
| M2 | WHO Ebola Response Team, *Ebola Virus Disease in West Africa — The First 9 Months of the Epidemic and Forward Projections*, NEJM 371:1481–95, 2014 — https://www.nejm.org/doi/full/10.1056/NEJMoa1411100 | Incubation **11.4 d**; serial interval = generation time **15.3 ± 9.3 d** (used for the *R* sanity check, §9); onset-to-death 7.5 ± 6.8 d; CFR among definitive outcomes **70.8% (69–73)**. The short onset-to-death is what makes a **3-day** reported-death lag credible (§4.4). |
| M3 | Kramer/Meltzer et al., *Projections of epidemic transmission and estimation of vaccination impact during an ongoing Ebola virus disease outbreak in Northeastern DRC, as of Feb. 25, 2019*, PLOS NTD — https://pmc.ncbi.nlm.nih.gov/articles/PMC6695208/ | Precedent for the exact model class used here: **negative-binomial autoregression** of additional cases on recent weekly counts, projected at 1–4 weeks, with short-term projections scoring best at the shortest horizons. My level-plus-trend parameterisation is that model in exponential form, with NB errors. |
| M4 | Bleichrodt/Chowell et al., *Retrospective evaluation of short-term forecast performance of ensemble sub-epidemic frameworks and other time-series models: mpox, 2022-23* — https://pmc.ncbi.nlm.nih.gov/articles/PMC10615009/ | Empirical support for M1: the **unweighted ensemble** sub-epidemic model most often gave the best 95% PI coverage and WIS at 1–4 weeks, beating ARIMA/GAM/SLR/Prophet. Reason to prefer a mixture over a single curve, and to err **wide**. |
| M5 | Chowell et al., *GrowthPredict* toolbox, Sci Rep 14:1224, 2024 — https://www.nature.com/articles/s41598-024-51852-8 | Phenomenological (GGM/GLM) growth models as the appropriate class for reported-count forecasting at these horizons; the damped-trend device used in §5. |
| M6 | Roddy/MacNeil et al., *Clinical Manifestations and Case Management … Bundibugyo, Uganda, 2007–2008* — https://pmc.ncbi.nlm.nih.gov/articles/PMC3532309/ | Historical **BDBV** benchmark: 93 putative / 56 lab-confirmed cases, 37 deaths; overall CFR 25%, **CFR among hospitalised lab-confirmed 42%**; median onset-to-death 9 d (range 3–20); mean 3.5 d onset-to-presentation. Used for the Uganda new-case CFR prior and as the historical CFR yardstick. |
| M7 | Historical BDBV outbreak CFR band, from the 2007 Uganda (≈32%, 131 cases / 42 deaths, some sources 25%) and 2012 DRC (≈34–55%, 38–62 cases / 13–34 deaths) outbreaks; summarised e.g. by CEPI, https://cepi.net/bundibugyo-virus-what-it-and-what-it-not | Historical CFR band ≈ **25–55%**, below Zaire ebolavirus (60–90%). Context only — the *reported* CFR in this outbreak sits near the top of it (§4.4) — not used as a constraint. |
| M8 | Althaus, *Ebola superspreading*, Lancet Infect Dis 15(5):507–8, 2015 — https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext | EVD offspring distribution is NB with mean **0.95 (0.57–1.34)** and dispersion **k = 0.18 (0.10–0.26)**; 72% of individuals infect no-one. Used for Uganda's cluster-size branching process. |
| M9 | WHO end-of-outbreak criteria (42 days = two maximal 21-day incubation periods after the last case's second negative test / safe burial) — https://www.who.int/docs/default-source/inaugural-who-partners-forum/who-recommended-criteria-for-declaring-the-end-of-the-ebola-virus-disease-outbreak.pdf | The rule against which Uganda's 86 case-free days are assessed (§7.1). |
| M10 | *Ebola virus disease mathematical models and epidemiological parameters: a systematic review*, Lancet Infect Dis, 2024 — https://www.thelancet.com/article/S1473-3099(24)00374-8/abstract (preprint https://www.medrxiv.org/content/10.1101/2024.03.20.24304571v1) | **New this round.** Pooled random-effect estimates: serial interval **15.4 d (13.2–17.5)** — corroborating M2's 15.3 used in the *R* check; symptom-onset-to-death **9.3 d (8.5–10.1)**; incubation 8.5 d (7.7–9.2); **symptom-onset-to-recovery 13.0 d (10.4–15.7)**. The last of these is what makes the §4.4 argument quantitative: an unresolved pool worth ~23 days of incidence cannot be explained by clinical time-to-outcome. |
| M11 | Roosa K, Tariq A, Yan P, Hyman JM, Chowell G, *Multi-model forecasts of the ongoing Ebola epidemic in the Democratic Republic of the Congo, March–October 2019*, J R Soc Interface 17(169):20200447, 2020 — https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568/ | **New this round.** Seven growth models fitted to weekly EVD incidence in DRC over 29 real-time forecast weeks; the authors' **performance-based multi-model approach selects models on realised prediction-interval coverage** and gives the most reliable forecasts. This is the published warrant for §3's procedure: re-weighting the regime mixture and widening the 50% band on the back-test's own coverage record rather than on in-sample fit. |

**One disclosure.** A search run for M7 (historical BDBV CFRs) returned, among its results, two items about the
**current** outbreak — a WHO Disease Outbreak News page and a 2026 review article. Per the data-discipline
rule I did **not** fetch either and have **not** used them: no current-outbreak figure or status claim from the
web enters this forecast. Every outbreak number below traces to `data/processed/`.

---

## 2. Framing

**`forecast_date` = 2026-09-15**, from the run context; a Tuesday (asserted in code, and cross-checked against
`dashboard_as_of_text: "Tuesday, 28 July 2026"` — 2026-07-28 + 49 d = 2026-09-15, and the Uganda metadata this
week reads `"Updated 49 days ago"`).

**Affected countries.** DRC — active, ~596 reported confirmed cases in the last exact week. Uganda — a
**contained-but-not-closed** chain: 20 confirmed cases, last new confirmed case 2026-06-21, 0 admissions and
0 active contacts at the last reading, but no end-of-outbreak record in the repository and a dashboard frozen
for 49 days. Per the brief, a contained-but-not-closed chain still counts, so Uganda is forecast. No other
country is in the repository, and there are no medevac-only cases to exclude.

**Anchors** = the latest reliable cumulative confirmed figures per country, re-derived independently by the
validator:

| country | `anchor_date` | cases | deaths | naive CFR | basis |
|---|---|---|---|---|---|
| DRC | **2026-09-12** | **7,200** | **3,475** | 0.4826 | ledger head; both series present; SitRep #121; monotone against 09-11 |
| Uganda | **2026-07-28** | **20** | **2** | 0.1000 | dashboard as-of date; the series has not moved since |

**Horizons** — the next four weekly reporting week-endings on/after `forecast_date`. The week-ending day is
**Sunday** in this outbreak: verified from the prior rounds' horizon dates (2026-08-02 … 10-04, all Sundays)
and re-derived in code by walking forward from `forecast_date` to the first `weekday() == 6`. `+0` is
`anchor_date`, so cumulative = anchor + running sum of weekly-new.

| horizon | `horizon_date` | weekday | days from DRC anchor | days from Uganda anchor | window length |
|---|---|---|---|---|---|
| +1 | 2026-09-20 | Sun | **8** | **54** | 8 d (Sun 09-13 … Sun 09-20 — two Sundays) |
| +2 | 2026-09-27 | Sun | **15** | **61** | 7 d |
| +3 | 2026-10-04 | Sun | **22** | **68** | 7 d |
| +4 | 2026-10-11 | Sun | **29** | **75** | 7 d |

The DRC anchor is a **Saturday**, so as last week the +1 increment spans 8 calendar days containing two
Sundays; §4.3 handles that with day-of-week weights. Uganda's +1 increment spans **54** days — the whole
stale-dashboard window plus one week. §7.2 handles that explicitly.

---

## 3. Back-test of every prior round — the 90% band has held since 08-18; the 50% band has not

`numbers_forecast_backtest_2026-09-15.py` scores all 36 DRC cumulative rows from the prior CSVs whose horizon
dates now lie inside the ledger, on the **increment** (anchor-relative), which is what the model actually
predicts:

| round | cases increment error | deaths increment error |
|---|---|---|
| 2026-07-28 | +34% … +46% | +29% … +36% |
| 2026-08-04 | −3% … −8% | −9% … −17% |
| 2026-08-11 | **−39% … −46%** | **−42% … −52%** |
| 2026-08-18 | +16% … +22% | +11% … +22% |
| 2026-08-25 | +10% … +20% | +16% … +20% |
| 2026-09-01 | **−14%** (+1 only) | **−7%** (+1 only) |

| | mean signed increment error | 50% coverage | 90% coverage |
|---|---|---|---|
| cases +1 … +4 | +1.1 / +4.6 / +3.4 / +0.5 % | 0.33 / 0.40 / 0.25 / 0.33 | 0.83 / 0.60 / 0.50 / 0.33 |
| deaths +1 … +4 | −0.3 / +2.0 / −1.5 / −7.1 % | 0.50 / 0.00 / 0.25 / 0.33 | 0.83 / 0.80 / 0.75 / 0.67 |
| **overall (n = 36)** | **+0.7 %** | **0.31** | **0.69** |

**The 2026-09-08 round, partially scored.** Its +1 horizon (2026-09-13) is one day past the ledger head, so
the back-test scores it pro-rata over the 7 of 8 days that have reported:

```
  2026-09-08  cases +1 (2026-09-13, 8 d): median increment 636;
              realised 7/8 days = 596 vs pro-rata 556   (+7.1%)
  2026-09-08 deaths +1 (2026-09-13, 8 d): median increment 288;
              realised 7/8 days = 300 vs pro-rata 252   (+19.0%)
```

Three conclusions:

1. **There is still no systematic level bias** (+0.7% overall on n = 36). The big failures remain **direction**
   failures: 07-28 extrapolated growth that stopped, 08-11 imposed a decline that never came. Both were
   single-round over-reactions to the most recent fortnight.
2. **But the two most recent partially-or-fully scored rounds are both low, and the deaths miss is large.**
   09-01's +1 was −14%/−7%; 09-08's +1 is running +7.1%/+19.0% against its pro-rata median. The prior's
   death-decline read (§4.4 of that document) is the specific thing that failed: it forecast 288 deaths in an
   8-day window that has already produced 300 in seven days. That is why ρ₀ rises and the ratio slope is
   shrunk this round.
3. **Coverage is asymmetric between the two bands, and the response is to hold width, not to add it.** Over
   all 36 rows, 50% coverage is **0.31** and 90% coverage **0.69**. But restricted to the 12 rows from the
   2026-08-18 round onward, 90% coverage is **12/12** while 50% coverage is **4/12**.

   Two things follow. First, the 90% band is doing its job in the current regime; its overall 0.69 is carried
   almost entirely by the 07-28 and 08-11 rounds, whose medians were 40%+ off and which no noise term could
   have covered — that is the regime mixture's job (§5), not the observation model's. Second, 4/12 at the 50%
   level is *not* by itself strong evidence of a narrow band: under a correctly-calibrated interval,
   P(≤4 of 12) = 0.19. Sizing it directly: the realised +1 increment errors from the four rounds outside the
   two direction failures are −3.3%, +16.3%, +20.0%, −14.3%, an rms of **14.3%**. This round's +1 increment
   has a modelled relative sd of 0.153, so its 50% half-width is 0.674 × 0.153 = **10.3%** and its 90%
   half-width 1.645 × 0.153 = **25.2%** — which against a true error sd of 14.3% would deliver 50% coverage of
   0.53 and 90% coverage of 0.92. The band is therefore *already* the right size for the current regime, and
   adding width on top of that would be over-correction.

   What the record does rule out is letting the band **shrink**, which this week's inputs would otherwise have
   done (front-matter item 4). So, following M11's performance-based principle — judge on realised PI
   coverage, not on in-sample fit — `LEVEL_LOGSD` is raised 0.075 → **0.085** and `k_day` is held at 20
   against an estimate of 37, which together offset the tightening and leave the relative widths within ~2% of
   the prior round's at every horizon. All of the substantive change this week is in the **centre** and in the
   **regime weights**, not in the noise.

---

## 4. DRC — evidence and arithmetic

### 4.1 What the feed actually did

Exact 7-day windows, no interpolation, both endpoints observed cumulatives
(`numbers_forecast_diagnostics_2026-09-15.py`, section E):

```
   window                 cases   deaths   deaths/cases
   2026-07-11 -> 07-18     +418    +228       0.545
   2026-07-18 -> 07-25     +856    +475       0.555     <- contains the 07-22 dump
   2026-07-25 -> 08-01     +548    +252       0.460
   2026-08-01 -> 08-08     +546    +303       0.555
   2026-08-08 -> 08-15     +651    +365       0.561
   2026-08-15 -> 08-22     +569    +317       0.557
   2026-08-22 -> 08-29     +527    +269       0.510
   2026-08-29 -> 09-05     +563    +264       0.469
   2026-09-05 -> 09-12     +596    +300       0.503     <- anchor week
```

**Cases: a six-week plateau with a three-week upward leg inside it.** 546 / 651 / 569 / 527 / 563 / **596**.
A log-linear regression on those six weekly totals gives a slope of **−0.00212/week = −0.00030/day**
(se 0.0198, **t = −0.11**) — flat to three decimal places. But the last three are strictly monotone increasing,
527 → 563 → 596, i.e. **+6.8%** then **+5.9%** week-on-week. Both readings are in the data and §4.2 reconciles
them.

**Deaths: the decline signal has largely evaporated.** 303 / 365 / 317 / 269 / 264 / **300**. Last week the
series read as a clean 28% fall from the 08-08 peak; the 09-12 week undoes about a third of that. The
log-linear slope on the six weekly totals is **−0.0339/week (t = −1.27)** — no longer significant. The
contemporaneous weekly deaths/cases ratio reads 0.555 / 0.561 / 0.557 / 0.510 / 0.469 / **0.503**; a linear
regression on those six gives slope **−0.01657/week**, residual sd 0.0235, se 0.0056, **t = −2.94** — still
significant, but **at 38% of last week's fitted −0.0432/week**. The divergence between flat cases and falling
deaths that drove last week's forecast is now much weaker, and §4.4 shrinks accordingly.

### 4.2 Growth: interval-censored fits over nine windows, both metrics

A quasi-Poisson log-linear model `log μ(t) = a + r·t` is fitted by Newton to the **daily increments**, with
multi-day reporting gaps handled exactly (a gap of *n* days contributes one observation of the summed
increment against the sum of the *n* modelled daily means). The 2026-07-22 dump step is excluded from every
fit. SEs are observed-information SEs inflated by the Pearson dispersion φ.

**Cases** (window ends at the anchor 2026-09-12):

```
   window  nobs  mu(09-12)     r/day    se(r)     phi   wk mult
       14    14      90.53   +0.0140   0.0087    1.42     1.103
       17    17      88.72   +0.0089   0.0066    1.48     1.064
       21    21      90.28   +0.0120   0.0048    1.43     1.088
       24    24      88.80   +0.0097   0.0042    1.61     1.070
       28    28      84.95   +0.0040   0.0035    1.84     1.028
       35    35      80.45   -0.0018   0.0031    2.76     0.987
       42    41      82.75   +0.0003   0.0024    2.85     1.002
       49    46      83.41   +0.0009   0.0019    2.78     1.006
       56    52      83.60   +0.0009   0.0017    3.40     1.006
```

This is the mirror image of last week's table. Everything from 35 to 56 days still reads r ≈ 0 (|r| ≤ 0.0018,
none significant), but the **21- and 24-day windows are now nominally significant positives** (t = 2.50 and
2.31) and the 14-day fit reads +0.0140. Leave-one-out at three window lengths shows none of this is one
observation: 21 d base +0.0120, LOO range **+0.0096 … +0.0135**; 28 d base +0.0040, LOO **+0.0028 … +0.0064**;
35 d base −0.0018, LOO **−0.0029 … −0.0001**.

**Why the 21-day *t*-statistic is not taken at face value.** The daily increments are strongly
autocorrelated — the quasi-Poisson φ of 1.4–3.4 already says so — and the 21-day window really contains
**three** independent weekly observations, not 21. Done properly on the weekly scale: the three weekly totals
527 → 563 → 596 give a slope of log(596/527)/2 = **+0.0616/week**, against a weekly residual log-sd of 0.0745
(§4.3), so se ≈ 0.0745/√2 = 0.053 and **t ≈ 1.17**. That is the honest strength of the recent upward leg: real
but not established.

Inverse-variance pooling of the 28-day fit (+0.0040 ± 0.0035) with the 14-day recency check
(+0.0140 ± 0.0087) gives **+0.00542/day (se 0.0033) = +3.9%/week**. Against that sit the 35/42/49/56-day fits
(−0.0018 … +0.0009) and the six-weekly-total regression (−0.00030/day). **Adopted growth centre:
+0.0010/day (+0.70%/week)** — roughly the midpoint of the six-week-flat read and one-fifth of the pooled
short-window read. It is deliberately far below the recent leg: §3's two catastrophic rounds both came from
extrapolating the last fortnight, and this is the smallest tilt toward the upside that the three rising weeks
justify.

**Deaths**, same procedure: 14 d +0.0055 ± 0.0144; 21 d +0.0062 ± 0.0069; 28 d **−0.0037 ± 0.0045**;
35 d −0.0089 ± 0.0034; 42 d −0.0054 ± 0.0026; 49 d −0.0009; 56 d +0.0001. Only the 35- and 42-day windows are
significantly negative and they are dominated by the fall away from the 08-08 peak. Inverse-variance pooling
of 28 d with 14 d gives **−0.00287/day (−2.0%/week)**. Deaths are therefore modelled off the ratio (§4.4)
rather than their own slope, but with a much smaller downward tilt than last week.

**Adopted level.** μ₀ = the anchor week's daily mean, **596/7 = 85.1429 cases/day** — a full Sunday-to-Saturday
week, therefore already day-of-week balanced, dump-free and gap-free. Cross-checks: 14-day mean
1,159/14 = 82.79; 28-day fitted endpoint 84.95; 42-day fitted endpoint 82.75; 21-day fitted endpoint 90.28;
14-day fitted endpoint 90.53. The spread across those is 82.75 … 90.53, i.e. **±4.5%** about 86.6 — *tighter*
than last week's ±7%. Level uncertainty is nevertheless **raised** to log-sd **0.085** (from 0.075), because
§3 says the 50% band, not the level estimate, is what has been failing. This is the single most consequential
deliberate mis-calibration in the document and it is made in the direction the back-test demands.

### 4.3 Observation noise, day-of-week, and the dump term

**Weekly overdispersion.** The six most recent weekly totals against the 42-day fitted means give ratios
1.030 / 0.975 / 0.915 / 0.990 / 1.136 / 0.955 → **log-sd 0.0745**, i.e. weekly cv ≈ 0.075. Matching that with
i.i.d. daily negative-binomial draws at μ ≈ 85/day gives k_day ≈ 37. **k_day = 20 is adopted** (weekly
cv ≈ 0.094) — deliberately noisier than the point estimate, because six weekly ratios identify a variance
badly and §3 says the failure mode is over-confidence. Last week's value was 17 on an empirical log-sd of
0.093; the empirical noise has fallen and the modelled noise is only partly following it down.

**Day of week.** 40 single-day steps in the last 42 days (dump excluded) give Mon 0.914, Tue 1.061, Wed 1.097,
Thu 0.944, Fri 1.103, Sat 1.025, **Sun 0.863**; grand mean 82.62/day. Sunday is clearly low and Monday
mildly so. With 5–6 observations per weekday these are noisy, so they are **shrunk 50% toward 1** and
renormalised to mean 1: Mon 0.957, Tue 1.030, Wed 1.048, Thu 0.972, Fri 1.051, Sat 1.012, **Sun 0.931**.
This matters mainly for +1, whose 8-day window (Sun 09-13 … Sun 09-20) contains **two** Sundays: its DOW
weight sums to **7.931 "average days"** rather than 8, i.e. the window is 0.9% light.

**Bulk reclassification ("dump").** One event in 121 days (§1.2), so hazard **0.0085/day** — between the plain
1/121 = 0.0083 and a Jeffreys Gamma(1.5, 121) mean of 0.0124, discounted for the 52 dump-free days since.
Size lognormal, median **280** (the observed excess was +296), log-sd **0.55** (a single observation does not
identify a spread; 0.55 spans ~115–680, and is documented as a judgement). Deaths attached at a lognormal
ratio, median **0.60**, log-sd 0.20, clipped to [0.20, 0.90] — the observed within-step ratio was 0.640.
P(≥1 event in the 29 days) = **0.218**. It is modelled as a **net addition**, not a pull-forward, because the
pool it draws from is large: `national_suspected_cases_under_investigation` stood at **14,673 on 2026-08-05**
(the last reading, now 38 days stale), and suspected cases in isolation are still running **813–869** on every
one of the last nine days reported.

### 4.4 Deaths: lag and ratio

**Lag.** Scanning the ratio of the recent weekly death totals to weekly case totals lagged *L* days
(six windows where available):

```
   L = 0 : mean 0.5259  sd 0.0342  cv 0.065   (n=6)
   L = 3 : mean 0.5057  sd 0.0187  cv 0.037   (n=4)
   L = 5 : mean 0.5365  sd 0.0566  cv 0.106   (n=6)
   L = 7 : mean 0.5358  sd 0.0652  cv 0.122   (n=6)
   L =14 : mean 0.5078  sd 0.1070  cv 0.211   (n=6)
```

The ratio is again most stable at a **short** lag and degrades monotonically beyond ~5 days. **L = 3 days is
retained.** This is not a clinical lag; it is the lag between two *reporting* streams driven by the same case
investigations. It is consistent with M2 (onset-to-death 7.5 ± 6.8 d) and M10 (pooled 9.3 d, 8.5–10.1) once
the ~3.5 d onset-to-presentation delay (M6) and lab turnaround are already inside the confirmation date.

**Ratio level.** Two routes, then blended:

*Route A — the empirical reported ratio.* The six-point regression (§4.1) fits the anchor week at **0.4845**
(against 0.5034 observed). Carrying **half** the fitted −0.01657/week slope forward ~1.1 weeks to the centre
of the +1 window gives **ρ ≈ 0.4754**, and a +1 case centre of
85.1429 × 7.931 × exp(0.00099 × 4.5) = **678.3** implies **322.5 deaths**.

*Route B — the death series' own extrapolation.* μ_D(anchor) = 300/7 = **42.857/day**; pooled r_D = −0.00287/day
(§4.2). Over the +1 window (7.931 DOW-weighted days, mean offset 4.5 d):
42.857 × 7.931 × exp(−0.00287 × 4.5) = **335.5**. Single-window variants: 28-day fit 304.7, 42-day fit 299.5,
21-day fit 343.9 — range **300–344**.

*Blend.* (322.5 + 335.5)/2 = **329.0**. Applied to the 3-day-lagged case mean over the +1 window — which
contains the **observed** 09-10 / 09-11 / 09-12 steps of 80 / 91 / 87 (mean 86.0, essentially the level) plus
five modelled days — that blend corresponds to **ρ₀ = 0.478**. The simulation's realised +1 death median is
**328**, i.e. the calibration reproduces the blend. **Slope: −0.008/week**, close to half the fitted
−0.01657, plus a t₅-tailed slope uncertainty of 0.026/week and a per-week residual log noise of 0.050
(the observed L = 0 cv is 0.065; the residual sd about the fitted ratio line is 0.0235/0.5259 = 0.045).

**Why the ratio, and not the resolved CFR, drives deaths.** At 2026-09-10 (the last date with a recovered
figure): naive cumulative CFR 3,398/7,022 = 0.4839; resolved CFR D/(D+R) = 3,398/5,069 = **0.6703**;
unresolved C−D−R = **1,953**. The unresolved pool has grown in every one of the last five Saturday-to-Saturday
weeks — 1,383 (08-01) → 1,506 → 1,580 → 1,672 → 1,764 → **1,881** (09-05), i.e. steps of
**+123 / +74 / +92 / +92 / +117**, mean **+99.6/week** — and then a further **+72 in the five days** to 1,953
at 09-10, because weekly resolutions (D+R = 423 / 577 / 477 / 435 / 446) persistently run ~100–150 below
weekly incidence. 1,953/596 × 7 = **22.9 days** of mean
time-to-resolution — against M10's pooled **onset-to-recovery of 13.0 days (10.4–15.7)** and onset-to-death of
9.3 days, and measured from *confirmation*, which is already days after onset. So the pool is inflated by an
administrative shortfall, most plausibly in **recovered** reporting (weekly R has been flat at 160–212 while
incidence ran 527–651). A naive steady-state argument — "resolutions must catch up to incidence, so weekly
deaths must rise to 0.60 × 596 ≈ 358" — would therefore be reading a reporting backlog as epidemiology. It is
**not** in the median. It is one of the two named reasons the death upper tail is kept open to +38…+52%
(§5; §8 item 3).

**Cumulative-CFR trajectory, for the band check.** 0.442 (08-01) → 0.457 → 0.470 → 0.479 → 0.482 → 0.481 →
**0.483** (09-12): it rose through August and has been flat within ±0.002 for four weeks. Lag-shifted variants
at the anchor: D/C(t−5) = 0.514, D/C(t−7) = 0.526, D/C(t−10) = 0.548, D/C(t−14) = 0.575. Historical BDBV CFRs
were ~25–55% (M6, M7), so the *reported* CFR here sits near the top of the historical band whatever happens
over the next month. The validator therefore requires the median cumulative CFR to stay inside **[0.42, 0.52]**
and the marginal weekly ratio inside **[0.35, 0.60]**, both entirely data-derived from the table above, and
the extreme 5th/95th **corner** bracket inside **[0.33, 0.62]** — the ceiling raised from last week's 0.60
because the anchor's own **resolved** CFR of 0.670 is the data-derived hard ceiling on where a cumulative CFR
could head, and 0.62 stays well inside it. (The corner is a marginal-extremes construction — lowest-5%
cases paired with highest-5% deaths — with negligible joint probability; the simulation's *joint* implied
cumulative CFR at +4 is 0.457 / 0.481 / 0.501 at q05/q50/q95.)

---

## 5. Model specification

Daily reported new confirmed cases, day *k* = 1 … 29 after the anchor:

```
   log mu(k) = log(lvl) + sum_{j<=k} r * DAMP^((j-1)/7) + W(k) + log(DOW_k)

   lvl  ~ LogNormal( log 85.1429 , 0.085 )                        level, §4.2
   r    ~ 4-regime mixture, each component Normal(m, s) scaled by Student-t(5):
              0.40   plateau         m = +0.0010   s = 0.0055      (  +0.7 %/wk )
              0.22   decline onset   m = -0.0145   s = 0.0075      (  -9.7 %/wk )
              0.06   rapid control   m = -0.0330   s = 0.0090      ( -20.6 %/wk )
              0.32   resurgence      m = +0.0180   s = 0.0105      ( +13.4 %/wk )
            mixture mean  +0.00099 /day  (+0.70 %/wk),  sd 0.01796 /day
   DAMP = 0.95 per week                                 damped trend, M5
   W(k) = random walk, daily innovation sd 0.018        process / structural drift
   DOW  = shrunk, renormalised weekday multipliers      §4.3
   cases(k) ~ NegBin( mu(k), k_day = 20 )               weekly cv ~= 0.094, §4.3
   + Poisson(0.0085/day) bulk-reclassification events, size LogNormal(280, 0.55)
```

Deaths, per weekly window *w* = 0 … 3:

```
   rho_w   = 0.478 * exp( beta * w + eps_w ),  clipped to [0.15, 0.80]
   beta    = -0.008 + 0.026 * Student-t(5)     per week,  §4.4
   eps_w   ~ Normal(0, 0.050^2)                per week
   deaths in window w ~ NegBin( rho_w * (mean case path over the window lagged 3 d) / n_days,
                                k_day = 18.0 ),  summed over the window
   + the deaths attached to any dump, at ratio LogNormal(0.60, 0.20) in [0.20, 0.90]
```

**Why a four-regime mixture rather than one growth rate.** M1/M4/M11: over 1–4 weeks the best-covering
forecasts come from ensembles over *trajectory shapes*, not from one fitted curve, and M11 in particular
selects on realised PI coverage for an EVD outbreak in this same country. The weights are argued, not fitted,
and each is anchored on something in §4:

- **plateau, 0.40** (was 0.38) — six consecutive weekly totals with a regression slope of t = −0.11; every fit
  from 35 to 56 days reads |r| ≤ 0.0018 with none significant;
- **decline onset, 0.22** (was 0.30) — the 35- and 42-day death fits (−0.0089, −0.0054/day) and the
  still-significant −1.7%/week fall in the reported deaths/cases ratio. Cut because the 28-day death fit has
  collapsed from −0.0163 to −0.0037 and the 21-day death fit is now positive;
- **rapid control, 0.06** (was 0.07) — the shape a large EVD outbreak takes once the last chains break; kept
  because the back-test's realised errors reached −46% and a −20%/week turn would otherwise sit outside the
  90% band;
- **resurgence, 0.32** (was 0.25) — three consecutive rising weekly totals (527 → 563 → 596); the 21- and
  24-day case fits at +0.0120 and +0.0097/day, both nominally significant; suspected cases in isolation
  holding at 813–869 across the last nine readings (a confirmation-throughput bottleneck would rebound); and
  the 14,673-strong investigation backlog at the last reading.

Student-t(5) tails and a mild 0.95/week damping (M5) trim nothing material from the median (the mixture mean
is +0.0010/day) while keeping a +13%/week resurgence from compounding unchecked for a month.

**Selected implied probabilities** (200,000 draws, seed 20260915): P(weekly-new at +4 < half the anchor week)
= **0.057**; P(weekly-new at +4 > 1.5× the anchor week) = **0.208**; P(cumulative cases at +4 at or below a
permanently flat 85.14/day path, 9,669) = **0.428** — i.e. the forecast is close to a coin-flip against
"nothing changes", tilted slightly to the upside, which is the honest reading of a six-week plateau whose last
three weeks rose.

---

## 6. Results

### DRC — anchor 2026-09-12: 7,200 cases / 3,475 deaths

| metric / type | +1 (09-20) | +2 (09-27) | +3 (10-04) | +4 (10-11) |
|---|---|---|---|---|
| **cases, new** median | **686** | **626** | **635** | **637** |
| 50% | 617 – 767 | 518 – 727 | 495 – 780 | 471 – 837 |
| 90% | 531 – 945 | 400 – 968 | 339 – 1,125 | 287 – 1,318 |
| **cases, cumulative** median | **7,886** | **8,512** | **9,147** | **9,784** |
| 50% | 7,817 – 7,967 | 8,358 – 8,694 | 8,879 – 9,470 | 9,376 – 10,293 |
| 90% | 7,731 – 8,145 | 8,165 – 9,043 | 8,535 – 10,080 | 8,853 – 11,321 |
| **deaths, new** median | **328** | **296** | **301** | **302** |
| 50% | 299 – 361 | 248 – 339 | 234 – 362 | 221 – 387 |
| 90% | 262 – 453 | 197 – 450 | 167 – 518 | 140 – 604 |
| **deaths, cumulative** median | **3,803** | **4,099** | **4,400** | **4,702** |
| 50% | 3,774 – 3,836 | 4,038 – 4,173 | 4,290 – 4,535 | 4,529 – 4,920 |
| 90% | 3,737 – 3,928 | 3,962 – 4,340 | 4,152 – 4,797 | 4,312 – 5,341 |

90% band on the cumulative **increment**, as a percentage of the median increment:

```
              +1              +2              +3              +4
   cases    77% .. 138%    74% .. 140%    69% .. 148%    64% .. 159%
   deaths   80% .. 138%    78% .. 139%    73% .. 143%    68% .. 152%
```

and the 50% band on the same basis:

```
              +1              +2              +3              +4
   cases    90% .. 112%    88% .. 114%    86% .. 117%    84% .. 120%
   deaths   91% .. 110%    90% .. 112%    88% .. 115%    86% .. 118%
```

Implied cumulative CFR along the median path: **0.482 / 0.482 / 0.481 / 0.481** (anchor 0.483); the joint
simulated 5th–95th range is [0.472, 0.493] at +1 widening to [0.457, 0.501] at +4, and the (much more extreme)
marginal corner bracket is [0.459, 0.508] at +1 widening to [0.381, 0.603] at +4. Marginal weekly
deaths/cases along the median path: **0.478 / 0.473 / 0.474 / 0.474**, against 0.503 observed in the anchor
week and 0.469–0.561 over the previous five — a shrunk continuation of the fitted downtrend, not a new level.

*Median convention.* The **cumulative** medians are the Monte-Carlo marginals. The **new** medians are the
successive differences of that median cumulative path, so that
`cumulative(+h) = anchor + Σ_{j≤h} new(+j)` holds exactly (the medians of right-skewed increments do not sum
to the median of their sum). The difference is small and is stated here for transparency: the marginal
medians of the weekly increments are cases **686 / 612 / 619 / 625** and deaths **328 / 289 / 290 / 291**, so
the reported +2…+4 new medians sit at roughly the 55th percentile of their own marginals. All 50%/90% bounds
on the new rows are the untouched marginal quantiles.

### Uganda — anchor 2026-07-28: 20 cases / 2 deaths

| metric / type | +1 (09-20) | +2 (09-27) | +3 (10-04) | +4 (10-11) |
|---|---|---|---|---|
| cases, new | 0 (0–0; 0–**1**) | 0 (0–0; 0–**1**) | 0 (0–0; 0–**1**) | 0 (0–0; 0–**1**) |
| cases, cumulative | 20 (20–20; 20–**21**) | 20 (20–20; 20–**22**) | 20 (20–20; 20–**23**) | 20 (20–20; 20–**23**) |
| deaths, new | 0 (0–0; 0–**1**) | 0 (0–0; 0–**1**) | 0 (0–0; 0–**1**) | 0 (0–0; 0–**1**) |
| deaths, cumulative | 2 (2–2; 2–**3**) | 2 (2–2; 2–**3**) | 2 (2–2; 2–**3**) | 2 (2–2; 2–**3**) |

(format: median (50% band; 90% band))

---

## 7. Uganda — evidence and arithmetic

### 7.1 State at the anchor: a frozen ledger and, for a seventh week, a frozen dashboard

* Cumulative confirmed **20**, deaths **2**, recoveries 18, **current admissions 0**, **active contacts under
  follow-up 0**, 821/831 contacts completed 21-day follow-up, 604 alerts (594 verified), 3,525 persons tested,
  5,465 travellers screened, **15 imported / 5 local**.
* Last new confirmed case **2026-06-21** → **37** consecutive zero-case reporting days to the end of the
  series, **86 days** before `forecast_date`, **112 days** by +4.
* **M9's 42-day clock:** 2026-06-21 + 42 d = **2026-08-02**, now 44 days past. An end-of-outbreak declaration
  is overdue on the repository's own evidence and would freeze the ledger at 20/2 by construction. No such
  declaration is recorded in the repository, so the chain is treated as contained-but-not-closed.
* Realised CFR **2/20 = 0.10**, far below M6's 42% among hospitalised confirmed BDBV cases — consistent with
  early detection in a small imported cluster.
* **This week's only new Uganda information is again the absence of any.** The case CSV is byte-identical for
  a **seventh** week (md5 `9a836659afc9253d71abd0bc4ca76fe6`; last touched by the 2026-08-04 sync), every
  snapshot field is unchanged, `dashboard_as_of_date` is still 2026-07-28, and the sole diff in the whole
  `data/processed/uganda/` tree at the latest sync is `dashboard_updated_relative` rolling
  "Updated 42 days ago" → **"Updated 49 days ago"**.

That last line cuts both ways and remains the crux of the Uganda tail. It proves the **scrape is live** — the
pipeline polled the dashboard on schedule — but it also shows the **dashboard itself has not refreshed for
49 days**. So a Ugandan case occurring after 2026-07-28 would be visible in this feed only if the MoH resumed
publishing to that dashboard. Two consequences, both applied:

1. the 2026-07-28 → 09-12 window is treated as only **partially informative** about whether an event occurred
   (§7.2), rather than as 46 days of observed zeros; and
2. a **visibility factor** of **0.62** is applied to every event: P(a real event is reflected in *this* feed
   by the horizon). Last week's 0.66 is lowered again because the one piece of live-backend evidence the
   earlier rounds leaned on (a revision of `total_persons_tested` at an unchanged as-of date) has now failed
   to repeat for **three** consecutive weeks.

**Median forecast: 0 new cases and 0 new deaths at every horizon; cumulative stays 20 / 2.** The whole
question is the upside.

### 7.2 Importation hazard — the upper tail

Calibrated on the in-repo record, with **DRC reported new confirmed cases** as the exposure metric:

| phase | window | DRC new confirmed | Uganda new confirmed | rate per source case |
|---|---|---|---|---|
| 1 — pre-hardening | 2026-05-14 → 06-21 | 1,048 − 8 = **1,040** | **20** | **0.019231** |
| 2 — hardened, PoE screening, **observed** | 2026-06-21 → 07-28 | 3,441.7 − 1,048 = **2,394** | **0** | zero-event evidence |
| 2 — hardened, **not observed** | 2026-07-28 → 09-12 | 7,200 − 3,441.7 = **3,758** | unknown | credited at **60%** |

(3,441.7 is the linear interpolation of the DRC cumulative at 2026-07-28, which the ledger brackets at
07-27 = 3,360 and 07-30 = 3,605.)

*Partial credit.* The hidden window is credited at **V_obs = 0.60** toward the zero-event evidence, and its
complement, **0.40 × 3,758 = 1,503 source cases**, is carried forward as *hidden exposure* inside the +1
window. This remains the single most consequential judgement in the Uganda block, and it is a deliberate
middle: crediting it at 1.0 ("no news = no case") would treat the same 3,758 source cases as both evidence and
exposure and would roughly halve the tail; crediting it at 0.0 would put P(a new reported case by +1) near
0.4, which no reading of a dashboard reporting 0 admissions and 0 active contacts supports.

```
   zero-event exposure  = 2,394 + 0.60 * 3,758            = 4,649 source cases
   Jeffreys Gamma(0.5, 4649)  : mean 1.076e-4 , 95th 4.132e-4
   rule of three over all 6,152 : 4.876e-4  -> the Jeffreys 95th is the TIGHTER bound,
                                               so the tail is not artificially inflated
   phase-1 rate x phase-2 exposure would have predicted 118.3 importations;  0 seen
```

Full model, simulated draw-by-draw **correlated with the DRC case path** (so a resurgent DRC epidemic raises
Uganda's exposure in the same draw):

* λ = the Jeffreys phase-2 posterior ("controls hold"), replaced in an **absorbing control-erosion**
  scenario by λ ~ Gamma(2, mean **1.374e-3** = the phase-1 rate ÷ 14), entered at cumulative probability
  **0.022 / 0.040 / 0.062 / 0.085** by +1 … +4 (the same ladder as the prior two rounds, deliberately *not*
  lowered despite 6,152 zero-event source cases and 86 case-free days, because a staler dashboard is a reason
  for caution, not confidence);
* exposure per window = that draw's DRC new confirmed cases, plus the 1,503 hidden source cases in +1;
* each event is visible with probability **0.62**;
* cluster size = index case + a branching process with NB offspring, mean **0.333** (Uganda's own 15 imported
  → 5 local) and **k = 0.18** (M8);
* CFR among new cases ~ Beta(2, 6): mean 0.25, 90% ≈ 0.06–0.52, straddling Uganda's realised 0.10 and M6's
  42%.

Resulting posterior probabilities (200,000 draws):

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| P(any new reported case **in that window**) | 0.134 | 0.053 | 0.062 | 0.071 |
| P(cumulative cases ≥ 21) | 0.134 | 0.168 | 0.203 | 0.238 |
| P(cumulative cases ≥ 22) | **0.049** | **0.067** | 0.088 | 0.113 |
| P(cumulative cases ≥ 23) | 0.027 | 0.037 | **0.051** | **0.067** |
| P(cumulative cases ≥ 24) | 0.017 | 0.024 | 0.034 | 0.046 |
| P(cumulative deaths ≥ 3) | **0.049** | 0.063 | 0.080 | 0.098 |
| P(any new reported death in that window) | 0.049 | 0.017 | 0.022 | 0.025 |

`hi50` (q75) for cumulative cases is **20** at every horizon because P(≥21) never reaches 0.25.
Cumulative-cases `hi90` = **21 / 22 / 23 / 23** are genuine q95 values. The +1 window carries ~3.5× the
exposure of any later window (1,503 hidden + ~686 forecast = 2,189, against ~626), which is why its
per-window event probability is much the largest.

### 7.3 Two declared floors, and why

Uganda's counts are single digits, so a 5% threshold lands on an integer boundary and a knife-edge decision
can hand back a row with *no* upside at all. The brief requires the upper bound to keep reflecting genuine
upside, so two bounds are **floored**, and both are declared here with the exact simulated numbers:

* **weekly-new deaths `hi90` = 1** at all four horizons. The raw q95 is **0** at every horizon
  (P(new death ≥ 1) = 0.049 / 0.017 / 0.022 / 0.025 — all below 5%). Reported as 1.
* **cumulative deaths `hi90` = 3 at +1.** The raw q95 is **2**: P(≥3) = **0.0493**, below 5% by 0.0007.
  +2/+3/+4 clear the threshold on their own (0.063 / 0.080 / 0.098 → q95 = 3). Reported as 3 throughout.

Weekly-new **cases** `hi90` = 1 needs no floor at any horizon (per-window P(≥1) = 0.134 / 0.053 / 0.062 /
0.071, all above 5%). All other Uganda values are untouched simulation quantiles.

---

## 8. Key assumptions, and where the data were too thin

1. **No turning point is imposed in either direction.** The case median drifts up at +0.70%/week, which is
   far *below* the 21-day fit (+8.8%/week) and the 28/14-day pooled read (+3.9%/week), and slightly above the
   six-weekly-total regression (−0.2%/week). The deaths median falls ~1%/week, against a ratio slope fitted at
   −1.7%/week and death fits spanning −0.0089 to +0.0062/day. Both medians therefore sit **inside** their own
   evidence and close to its flat end. That is the deliberate response to §3: the two rounds that failed badly
   (07-28, 08-11) both extrapolated the most recent fortnight aggressively, in opposite directions, and last
   week's round did so mildly and was still low.
2. **The biggest single risk this week is the mirror image of last week's.** Last week the fitting window had
   just been re-dated and the read was a plateau-with-decline; this week the three newest weekly totals rise
   monotonically and the read is a plateau-with-drift-up. If the 527 week (08-22 → 08-29) was an
   under-reporting trough rather than a genuine low, then 563 and 596 are a *recovery to trend*, not growth,
   and the +0.70%/week drift is too high. Defence: the drift is small, the damping trims it further, and the
   90% lower bound at +4 (**8,853**, an increment 36% below median, equivalent to ~57 cases/day sustained for
   a month) is what covers being wrong about this. Symmetrically, if the 21-day fit is right, the +4 `hi90` of
   **11,321** corresponds to ~142 cases/day sustained for a month.
3. **The unresolved-case pool still points upward and is deliberately not in the median.** 1,953 confirmed
   cases were neither dead nor recorded recovered at 2026-09-10, and the pool has grown in each of the last
   five weeks (mean +99.6/week). A steady-state argument (resolutions must eventually equal incidence; resolved CFR is 0.670)
   would put weekly deaths at ~358 rather than the 296–328 forecast here. §4.4 argues the shortfall is an
   administrative gap in **recovered** reporting rather than deferred deaths, on the grounds that
   1,953/596 × 7 = 22.9 days exceeds M10's pooled onset-to-recovery of 13.0 days (10.4–15.7) and
   onset-to-death of 9.3 days (8.5–10.1) — and is measured from *confirmation*, which is later still. If that
   is wrong, deaths are low, which is why the deaths `hi90` runs to **+38…+52%** of the median increment and
   why the +4 deaths `hi90` of 5,341 corresponds to ~450 reported deaths/week sustained for a month.
4. **Reported confirmations are throughput-limited, and that is part of the target.** ~14,700 suspected cases
   were under investigation at the last reading (2026-08-05, now **38 days stale**), and suspected cases in
   isolation have held at 813–869 across the last nine reported days. Because the target is *reported*
   confirmed counts, that backlog is modelled as an **upside** (the dump term, P = 0.218 over the horizon),
   not netted out. The suspected-case columns themselves have not reported since 2026-08-08, so this term
   rests on a five-week-old stock figure — the thinnest input in the DRC block.
5. **The three-day nowcast gap is not exploited.** 2026-09-13 … 09-15 have happened but are unreported, and
   there is no post-anchor observation to condition on. The +1 window is therefore genuinely 8 modelled days,
   and its band is wider than it would be with a floor. If the 09-13/14/15 SitReps run at the observed
   09-09 … 09-12 rate (~89/day, with 09-13 a Sunday), the +1 median of 686 will prove roughly right; if they
   run at the 21-day fitted rate (~90.3/day and rising) it will prove ~3% low.
6. **The dump size distribution is one observation.** Hazard 0.0085/day is defensible from 1 event in 121
   days; median 280 is the observed excess; **log-sd 0.55 is a judgement, not an estimate.** The right tail of
   the cases forecast is sensitive to it, though less than one might fear — measured by re-running with the
   hazard set to zero (60,000 draws, same seed): the +4 cases `hi90` falls 11,323 → **11,197** (−126), the +1
   `hi90` 8,145 → **8,063** (−82), the +4 deaths `hi90` 5,338 → **5,244** (−94), the +4 cases median
   9,782 → **9,701** (−81) and the +4 deaths median 4,701 → **4,656** (−45).
7. **Deaths and cases are coupled more loosely in the model than in the data, on purpose.** The simulated
   weekly deaths/cases ratio spans 0.372–0.619 (5th–95th) at +1 and 0.343–0.636 at +4, while the *observed*
   ratio cv over the last six weeks is 0.065. A tightly-coupled specification would give a much narrower
   simulated ratio. The wider coupling is kept because §3's 90% coverage of 0.69 says the failure mode has
   been over-confidence, and because it is the deaths band that has to absorb assumption 3.
8. **The band width is a performance-based override of this week's variance estimates.** The empirical weekly
   overdispersion *fell* (log-sd 0.093 → 0.0745, implying k_day ≈ 37) and the level cross-checks tightened
   (±7% → ±4.5%). Taken at face value both would have produced a materially narrower forecast than last
   round's. They are overridden — `LEVEL_LOGSD` 0.075 → 0.085, `k_day` held at 20 — so that the relative band
   widths land within ~2% of the prior round's (90% band on the +1 increment 78–140% → **77–138%**; on the +4
   increment 66–165% → **64–159%**). The override is deliberate and M11-style: six weekly ratios identify a
   variance badly, and §3's record says the historical failure mode is over-confidence. The honest caveat is
   that this is *not* a widening — the bands are essentially where they were, and the 90% relative width at
   +4 is in fact ~4 points narrower, because the median moved up toward the resurgence scenario and so sits
   closer to its own upper tail.
9. **Uganda: everything rests on a 49-day-old dashboard.** The V_obs = 0.60 partial credit (§7.2) and the
   visibility factor 0.62 are argued, not estimated, and they move the tail by a factor of ~3 between their
   plausible extremes. No in-repo evidence discriminates between them. Consequently the Uganda rows should be
   read as *"the median is solid; the exact height of the tail is not"*. The median is solid for a reason
   independent of all of this: with 0 admissions, 0 active contacts, 821/831 contacts cleared and M9's clock
   expired on 2026-08-02, every plausible parameterisation puts P(≥21 reported cases) well under 0.5 at every
   horizon.
10. **The Uganda new-case CFR is a prior, not an estimate.** Beta(2, 6) is chosen to straddle Uganda's
    realised 2/20 = 0.10 and M6's 42% among hospitalised confirmed BDBV cases. With ~0.07 probability of any
    new case at all by +4, the data are far too thin for anything better; this is flagged rather than defended.
11. **Uganda's phase-1 rate is not used for the median and would be absurd if it were.** 0.019231 per DRC
    source case applied to the 6,152 phase-2 source cases predicts **118.3** importations against 0 observed.
    It enters only as the anchor for the erosion scenario's mean (÷14).

---

## 9. Self-check

`scripts/numbers_forecast_selfcheck_2026-09-15.py`, run against the emitted CSV alone and re-deriving both
anchors from `data/processed/` by its own rules: **334 checks, all pass.**

| requirement | result |
|---|---|
| header matches the required schema, and is identical to `2026-09-08_full.csv` | pass |
| 32 rows; **16 per country**; one row per country × metric × type × horizon; same row ordering as the prior file | pass |
| `metric ∈ {cases,deaths}`, `type ∈ {new,cumulative}`, `horizon ∈ {+1..+4}` | pass |
| all values non-negative integers | pass |
| `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 32 rows | pass |
| 50% and 90% widths non-decreasing with horizon on all 16 series; **strictly** increasing on all 8 DRC series | pass |
| `horizon_date` = the next four Sunday week-endings on/after `forecast_date` (re-derived, not copied) | pass — 09-20, 09-27, 10-04, 10-11 |
| `anchor_date` and `days_from_anchor` consistent with the independently re-derived anchors | pass — DRC 8/15/22/29 from 2026-09-12; Uganda 54/61/68/75 from 2026-07-28 |
| every cumulative bound ≥ anchor | pass |
| cumulative median = anchor + running sum of the new medians, both metrics, both countries | pass |
| implied cumulative CFR (median path) inside the data-derived [0.42, 0.52] | pass — 0.4822 / 0.4816 / 0.4810 / 0.4806 |
| implied marginal weekly deaths/cases inside [0.35, 0.60] | pass — 0.478 / 0.473 / 0.474 / 0.474 |
| CFR corner brackets (lo90 D ÷ hi90 C, hi90 D ÷ lo90 C) inside [0.33, 0.62] | pass — [0.459, 0.508] at +1 … [0.381, 0.603] at +4 |
| source ledgers non-decreasing (data integrity) | pass |
| implied *R* from the median weekly case path, gamma generation interval mean 15.3 sd 9.3 (M2, corroborated by M10's 15.4) inside [0.75, 1.15] | pass — **1.016 / 1.094 / 1.032 / 1.007** |
| every outbreak figure traces to `data/processed/`; every method parameter traces to M1–M11 | pass, §1 |

*R sanity check in full.* With a gamma generation interval of shape (15.3/9.3)² = 2.7066 and scale
9.3²/15.3 = 5.6529 (M2), `R = (1 + r·scale)^shape`. The median weekly case path (+1 normalised from 8 days to
7) gives r = +0.00102, +0.00600, +0.00204, +0.00045 /day across the four steps and **R = 1.016, 1.094, 1.032,
1.007** — a forecast sitting essentially on the epidemic threshold, which is what a six-week plateau with a
mild recent uptick means. The growth mixture's four regime centres map to R = **1.015** (plateau), **0.793**
(decline onset), **0.572** (rapid control) and **1.300** (resurgence).

---

**Scope reminder.** This document and `forecasts/numbers/2026-09-15_full.csv` forecast **reported confirmed
counts** and nothing else. They do not forecast curve-shape change, cross-border spillover, or true burden net
of under-ascertainment.
