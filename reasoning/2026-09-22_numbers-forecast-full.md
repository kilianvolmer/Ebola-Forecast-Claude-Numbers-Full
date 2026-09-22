# Four-week-ahead count forecast — 2026 Bundibugyo EVD outbreak (DRC + Uganda)

**forecast_date:** 2026-09-22 (Tuesday — verified in code: `FORECAST_DATE.weekday() == 1`)
**Output CSV:** `forecasts/numbers/2026-09-22_full.csv` — 32 rows = 2 countries × 2 metrics × 2 types × 4 horizons
**Scripts.** This run was instructed to write **only** the two output files into the repository, so the
analysis scripts live in the session scratchpad
`/tmp/claude-0/-home-user-Ebola-Forecast-Claude-Numbers-Full/d5441aaf-d502-5970-9473-d4933140fc7b/scratchpad/`
and are **not** committed. They are:

- `diag.py` — integrity screen of the DRC ledger, daily/weekly increment tables, outlier scan, exact 7-day
  windows on both the Friday and the Saturday grid, day-of-week screen, deaths-lag, CFR and
  resolution-accounting reads, Uganda staleness screen
- `growth.py` — interval-censored quasi-Poisson log-linear growth fits over nine window lengths for both
  metrics, leave-one-out robustness at four window lengths, inverse-variance pooling, weekly-total
  regressions on two grids, deaths/cases ratio regression, weekly overdispersion
- `backtest.py` — scores every prior `forecasts/numbers/*_full.csv` against the realised ledger (increment
  error, 50%/90% coverage), plus a **partial-window** score of the 2026-09-15 round, whose +1 horizon
  (2026-09-20) is two days past the ledger head
- `lag.py` — matched-window deaths-lag scan and the resolution/unresolved-pool accounting
- `mc.py` — the 200,000-draw Monte-Carlo (seed 20260922) for both countries; `mc_nodump.py` is the
  zero-hazard sensitivity variant
- `emit.py` — quantile extraction and CSV emission
- `selfcheck.py` — an **independent** validator that re-derives both anchors from `data/processed/` by its own
  rules and checks 436 structural constraints against the emitted CSV alone (it does not import the forecast
  script or the simulation). **All 436 pass.**

Because the scripts are not in the repository this round, §5 states the model in full so that the forecast is
reproducible from this document alone.

**Target.** *Reported* **confirmed** cumulative cases and deaths — the `national_cumulative_confirmed_cases`
and `national_cumulative_confirmed_deaths` series for DRC, and `cumulative_confirmed_cases` /
`cumulative_deaths` for Uganda — and the weekly increments, as they will stand in the national reporting feeds
at each horizon date. Suspected cases and suspected deaths are in the DRC feed and are **excluded** from the
target (they enter only as an upside argument, §4.3). This is a forecast of **reported counts only**. It is
not a forecast of curve-shape change (`forecasts/turning_points/`), of cross-border spillover
(`forecasts/spread/`), or of true burden net of under-ascertainment (`forecasts/underreporting/`).

**Prior.** `reasoning/2026-09-15_numbers-forecast-full.md` + `forecasts/numbers/2026-09-15_full.csv` were read
as a prior and back-tested (§3). The architecture is retained in outline — damped growth, four-regime
Monte-Carlo ensemble, Jeffreys importation hazard for Uganda — and **five things change materially, none
copied**:

1. **The centre moves down, and the anchor grid moves with the ledger.** The anchor is now
   **2026-09-18 (Friday)**, so the exact-week grid is Friday-to-Friday. The week 2026-09-11 → 09-18 delivered
   **501 confirmed cases and 239 confirmed deaths**, against **591 / 303** in the week before it — −15.2% and
   −21.1%. The adopted growth centre moves from **+0.0010/day (+0.70%/week)** to **−0.0033/day
   (−2.29%/week)** and the level from 85.14 to **71.57 cases/day**.
2. **The prior round's upward tilt is falsified out-of-sample, and that drives the reversal, not the single
   low week.** The 2026-09-15 round's +1 median increment of 686 cases is running **−19.5%** against the six
   of its eight days that have reported (deaths −18.3%, §3). Last week's warrant for tilting up was three
   consecutive rising weekly totals (527 → 563 → 596); that run is broken.
3. **Regime weights shift back toward the downside — by less than the week's move.** plateau 0.40 → **0.40**
   (centre +0.0010 → **−0.0025**), decline onset 0.22 → **0.29**, rapid control 0.06 → **0.07**, resurgence
   0.32 → **0.24**. The mixture mean goes +0.00099 → **−0.00330/day**. This is a −0.0043/day swing against a
   14-day fit that moved −0.0313/day, i.e. the forecast follows about one-seventh of the week's move.
4. **The bands widen, and this time the data ask for it.** Weekly overdispersion about the 42-day fitted trend
   rose from log-sd 0.0745 to **0.0911**, and the spread across the level cross-checks from ±4.5% to
   **±6.8%**. Both moved *up*, so `LEVEL_LOGSD` goes 0.085 → **0.095** and `k_day` 20 → **18**. Last round's
   width was a performance-based override of variance estimates that had fallen; this round's is the estimates
   themselves.
5. **The deaths lag is re-read from 3 days to 2.** On a matched-window scan (§4.4) the L = 3 advantage that
   held last week did not survive the new week: the coefficient of variation of the weekly deaths/cases ratio
   is now 0.055 at L = 0, **0.052 at L = 1**, **0.056 at L = 2** and 0.070 at L = 3. L = 2 is adopted as the
   middle of the indistinguishable short lags.

---

## 1. Sources

### 1.1 Outbreak figures — repository only

| Item | File | Provenance / head |
|---|---|---|
| DRC daily cumulative confirmed cases / deaths / recovered / suspected / isolation / under-investigation, **2026-05-14 → 2026-09-18** (120 rows; 119 with cases and 119 with deaths) | `data/processed/DRC_numerical_data_daily.csv` | INSP RDC daily SitReps. `DRC_numerical_data_daily_metadata.json` names the authoritative GitHub mirror `https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/`, whose head for cases / deaths / recovered / isolation is **2026-09-16 → 7,475 / 3,605 / 1,798 / 905**, matching the ledger row exactly. Five of the last eight ledger days come from the INSP SitRep parser (below). |
| Uganda daily new/cumulative confirmed cases, 2026-05-15 → **2026-07-28** (66 rows) — **byte-identical for an eighth consecutive week**, md5 `9a836659afc9253d71abd0bc4ca76fe6`; last touched by the 2026-08-04 sync | `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda MoH dashboard |
| Uganda snapshot at 2026-07-21 and **2026-07-28**: cumulative confirmed 20, cumulative deaths 2, recoveries 18, current admissions 0, active contacts under follow-up 0, 821/831 contacts completed 21-day follow-up, 604 alerts (594 verified), 3,525 persons tested, 5,465 travellers screened, **15 imported / 5 local** | `data/processed/uganda/numerical_data_uganda_numerical_values.csv`, `numerical_data_uganda_metadata.json` | Uganda MoH dashboard |
| Evidence that INSP SitReps get revised/superseded | `data/processed/outdated_INSP_reports.csv` (3 supersessions) | — |

Both feeds are **national-authority** sources (INSP RDC; Uganda MoH), so no WHO-vs-aggregator reconciliation
was required and none was performed. Anchors are kept **per country** and never mixed.
**No current-outbreak figure in this document or in the CSV comes from the web.**

*Provenance of the last eight ledger days.* `insp_gap_fallbacks` / `insp_fallback` in the metadata mark
**2026-09-11, 09-12, 09-14, 09-17 and 09-18** as parser-sourced; **09-13, 09-15 and 09-16** come from the
mirror. The parser rows are:

- **2026-09-11** — SitRep #120, `https://insp.cd/sitrep-n120-mvebdb-11-09-2026/` → 7,113 / 3,437
- **2026-09-12** — SitRep #121, `https://insp.cd/sitrep-n121-mvebdb-12-09-2026/` → 7,200 / 3,475
- **2026-09-14** — SitRep #123, `https://insp.cd/sitrep-n123-mvebdb-14-09-2026/` → 7,345 / 3,545 (also
  recovered 1,753 and isolation 938)
- **2026-09-17** — SitRep #126, `https://insp.cd/sitrep-n126-mvebdb-17-09-2026/` → 7,541 / 3,639
- **2026-09-18** — SitRep #127, `https://insp.cd/sitrep-n127-mvebdb-18-09-2026/`
  (PDF `.../SitRep_MVEBDB_127_18_09_2026.pdf`) → **7,614 / 3,676** — the anchor.

**An out-of-sample check on the parser.** The mirror-sourced rows now bracket a parser row monotonically:
7,258 (09-13, mirror) < 7,345 (09-14, parser) < 7,404 (09-15, mirror), and 3,510 < 3,545 < 3,577 on deaths.
The mirror also advanced from 09-10 to 09-16 in this sync **without revising a single earlier ledger date**
(§1.2), so no parser value it now overlaps was contradicted. That is the strongest evidence so far that the
parser rows can carry the anchor.

*Same-date source conflicts inside the DRC feed.* The pipeline still prefers the parser at exactly two dates
(`"parser_preferred_dates": ["2026-08-08", "2026-08-25"]`) — 2026-08-08 (SitRep #86, **4,294 / 1,960**) and
2026-08-25 (SitRep #103, **5,713 / 2,744**). Both were confirmed out-of-sample two rounds ago and neither has
moved since. The only new same-date conflicts are at 2026-09-13 and 2026-09-15, both on
`national_cumulative_recovered_cases` (mirror 1,726 / 1,776 vs parser "7"), both resolved to the mirror.
Neither touches a targeted column.

### 1.2 Data-quality screen — a second clean append, and the same recovered mis-parse

`git diff 1026b30 85df310 -- data/processed/DRC_numerical_data_daily.csv` is a **pure append of six rows**
(2026-09-13 … 2026-09-18) with **zero back-revisions to any earlier date**. That is two clean syncs in a row.
The label-repair machinery stays retired.

The "recovered = 7" parse fault seen at SitRep #121 last round recurred at **#126 (2026-09-17)** and was again
suppressed: the recovered column is **blank** at 09-17 and 09-18 in
`data/processed/DRC_numerical_data_daily.csv`, and the recovered head therefore stays **1,798 at 2026-09-16**.
At 09-13 and 09-15 the same "7" was outvoted by the mirror (1,726 / 1,776). Confirmed cases and confirmed
deaths — the only two columns this forecast targets — are unaffected at every date.

**Integrity of the current ledger** (`diag.py`, §A):

* cases n = 119, deaths n = 119, recovered n = 99 — **zero monotonicity violations on all three**;
* **no row with deaths > cases** and **no row with recovered > cases**;
* **every calendar day from 2026-08-06 to 2026-09-18 carries a cases and a deaths figure** — 44 consecutive
  complete days, with no hole. The last multi-day gap-step anywhere is 2026-08-04 → 08-06, 45 days before the
  anchor, so the whole fitting window used below is gap-free and the interval-censoring machinery (§4.2) has
  nothing to do inside 42 days.

**Outlier / backlog-dump scan** (step rate > 3× the ±4-day local median rate **and** excess > 100, run on the
whole 127-day record): exactly **one** flag, **2026-07-22** (+369 cases / +236 deaths against local medians
72.5 / 37.0; within-step ratio 236/369 = 0.640). It is kept in the anchor — the anchor is the *reported*
figure — and excluded from every growth and ratio estimate. **58 dump-free days** have now passed.

**Right-truncation.** The ledger head is 2026-09-18 and `forecast_date` is 2026-09-22, so the four days
2026-09-19 … 09-22 have elapsed (the last of them only in part) but are not in the feed. There is **no
post-anchor observation to condition on and no floor**: those days sit inside the +1 window and are modelled,
not observed. The nowcast gap is one day longer than last round's and the +1 window is one day longer
(9 days rather than 8), which is part of why the +1 band is slightly wider (−24%/+42% on the increment,
against −23%/+38% last round).

**Staleness of the non-target columns.** `national_suspected_cases_under_investigation` last reported
2026-08-05 (**44 days stale**, value 14,673) and `national_cumulative_suspected_cases` 2026-08-08
(**41 days stale**). `national_suspected_cases_in_isolation` is current to 2026-09-16 and — importantly this
week — has **stepped up**: 851 / 819 / 813 / 833 / 823 / 837 over 09-05 … 09-10, then **905 / 938 / 930 / 905**
over 09-13 … 09-16. See §4.3 and §8 item 3.

### 1.3 Method / parameter sources — web only, no outbreak counts taken

All re-verified by search or fetch on **2026-09-22**. Nothing below contributes a current-outbreak number.

| # | Source | What is used |
|---|---|---|
| M1 | Chowell G, Dahal S, Tariq A, Roosa K, Hyman JM, Luo R, *An ensemble n-sub-epidemic modeling framework for short-term forecasting epidemic trajectories: Application to the COVID-19 pandemic in the USA*, PLOS Comput Biol 18(10):e1010602, 2022 — https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1010602 | The principle that an epidemic trajectory is best forecast as an **ensemble over plausible shapes — plateaus, resurgences, waves with multiple peaks** — rather than one fitted curve, and that ensembles over more top-ranking sub-models forecast better than a single model or ARIMA. §5's four-regime growth mixture is a coarse, explicit version of this. |
| M2 | WHO Ebola Response Team, *Ebola Virus Disease in West Africa — The First 9 Months of the Epidemic and Forward Projections*, NEJM 371:1481–95, 2014 — https://www.nejm.org/doi/full/10.1056/NEJMoa1411100 (DOI 10.1056/NEJMoa1411100) | Incubation **11.4 d**; serial interval = generation time **15.3 ± 9.3 d** (used for the *R* sanity check, §9); onset-to-death 7.5 ± 6.8 d; CFR among definitive outcomes **70.8% (69–73)**. The short onset-to-death is what makes a **2-day** reported-death lag credible (§4.4). |
| M3 | Kramer/Meltzer et al., *Projections of epidemic transmission and estimation of vaccination impact during an ongoing Ebola virus disease outbreak in Northeastern DRC, as of Feb. 25, 2019*, PLOS NTD — https://pmc.ncbi.nlm.nih.gov/articles/PMC6695208/ | Precedent for the exact model class used here. Re-read this round: the authors' final model is a **negative-binomial (log-link) autoregression** of additional cases on new cases in the previous two and four weeks and their ratio, projected 1–4 weeks, and they report that "models consistently scored higher on shorter-term forecasts", with log-likelihood declining and intervals widening as the horizon lengthens. My level-plus-trend parameterisation is that model in exponential form, with NB errors, and §6's widening bands are the same phenomenon. |
| M4 | Bleichrodt A, Luo R, Kirpich A, Chowell G, *Retrospective evaluation of short-term forecast performance of ensemble sub-epidemic frameworks and other time-series models: the 2022–2023 mpox outbreak across multiple geographical scales* — https://pmc.ncbi.nlm.nih.gov/articles/PMC10615009/ | Empirical support for M1 across twelve model variants: the **n-sub-epidemic unweighted ensemble** "performed best most frequently across forecasting horizons and locations" on 95% PI coverage and on WIS, beating ARIMA/GAM/SLR/Prophet. Reason to prefer a mixture over a single curve, and to err **wide**. |
| M5 | Chowell et al., *GrowthPredict* toolbox, Sci Rep 14:1224, 2024 — https://www.nature.com/articles/s41598-024-51852-8 | Phenomenological (GGM/GLM) growth models as the appropriate class for reported-count forecasting at these horizons. |
| M6 | Roddy/MacNeil et al., *Clinical Manifestations and Case Management of Suspected Hemorrhagic Fever … Bundibugyo, Uganda, 2007–2008* — https://pmc.ncbi.nlm.nih.gov/articles/PMC3532309/ | Historical **BDBV** benchmark, re-fetched this round: **93 putative / 56 lab-confirmed cases, 37 deaths; overall CFR 25%** ("the lowest of recorded major human EHF outbreaks"), **CFR among hospitalised lab-confirmed 42%** (11/26); **median onset-to-death 9 d (range 3–20)**; median onset-to-discharge 9.9 d; **mean onset-to-presentation 3.5 d (0–8)**. Used for the Uganda new-case CFR prior and as the historical CFR yardstick. |
| M7 | Historical BDBV outbreak CFR band, from the 2007 Uganda (≈25–32%) and 2012 DRC (≈34–55%) outbreaks; summarised e.g. by CEPI, https://cepi.net/bundibugyo-virus-what-it-and-what-it-not | Historical CFR band ≈ **25–55%**, below Zaire ebolavirus (60–90%). Context only — the *reported* CFR in this outbreak sits near the top of it (§4.4) — not used as a constraint. |
| M8 | Althaus CL, *Ebola superspreading*, Lancet Infect Dis 15(5):507–8, 2015 — https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext | EVD offspring distribution fitted to 152 infections in Guinea is NB with mean **0.95 (0.57–1.34)** and dispersion **k = 0.18**; **72% of individuals infect no-one**. Used for Uganda's cluster-size branching process. |
| M9 | WHO end-of-outbreak criteria (42 days = two maximal 21-day incubation periods after the last case's second negative test / safe burial) — https://www.who.int/docs/default-source/inaugural-who-partners-forum/who-recommended-criteria-for-declaring-the-end-of-the-ebola-virus-disease-outbreak.pdf | The rule against which Uganda's 93 case-free days are assessed (§7.1). |
| M10 | *Ebola virus disease mathematical models and epidemiological parameters: a systematic review*, Lancet Infect Dis, 2024 — https://www.thelancet.com/article/S1473-3099(24)00374-8/abstract (preprint https://www.medrxiv.org/content/10.1101/2024.03.20.24304571v1) | Pooled random-effect estimates from 1,280 parameters in 522 papers: serial interval **15.4 d (13.2–17.5)** — corroborating M2's 15.3 used in the *R* check; **symptom-onset-to-death 9.3 d (8.5–10.1)**; incubation 8.5 d (7.7–9.2); **symptom-onset-to-recovery 13.0 d (10.4–15.7)**. The last of these is what makes the §4.4 argument quantitative: an unresolved pool worth ~29 days of incidence cannot be explained by clinical time-to-outcome. |
| M11 | Roosa K, Tariq A, Yan P, Hyman JM, Chowell G, *Multi-model forecasts of the ongoing Ebola epidemic in the Democratic Republic of Congo, March–October 2019*, J R Soc Interface 17(169):20200447, 2020 — https://royalsocietypublishing.org/rsif/article/17/169/20200447 | Seven dynamic models fitted to WHO-SitRep weekly EVD incidence in DRC, compared over real-time 1–4-week forecasts; the authors' **performance-based multi-model approach** selects models on realised out-of-sample performance. This is the published warrant for §3's procedure: re-weighting the regime mixture on the back-test's own record rather than on in-sample fit. |
| M12 | **New this round.** McKenzie E, Gardner ES Jr, *Damped trend exponential smoothing: a modelling viewpoint*, Int J Forecasting 26(4):661–665, 2010 — https://doi.org/10.1016/j.ijforecast.2009.07.001 (record: https://strathprints.strath.ac.uk/25635/) | The formal justification for the `DAMP = 0.95/week` term in §5. Projecting a constant trend "often overshoots the data, especially for long forecast horizons"; damped-trend smoothing has "performed well in numerous empirical studies" over two decades, and the damping parameter is interpretable **directly as the persistence of the linear trend**. That is exactly the claim being made about a growth rate estimated from three to six weekly observations of an outbreak that has now reversed direction twice in three rounds. |

**One disclosure.** As in prior rounds, searches run for the historical-CFR and end-of-outbreak items returned
results about the **current** outbreak among their hits. Per the data-discipline rule I did **not** fetch any
of them and have **not** used them: no current-outbreak figure or status claim from the web enters this
forecast. Every outbreak number below traces to `data/processed/`.

---

## 2. Framing

**`forecast_date` = 2026-09-22**, from the run context; a Tuesday (asserted in code, and cross-checked against
`dashboard_as_of_text: "Tuesday, 28 July 2026"` — 2026-07-28 + 56 d = 2026-09-22, and the Uganda metadata this
week reads `"Updated 56 days ago"`).

**Affected countries.** DRC — active, 501 reported confirmed cases in the last exact week. Uganda — a
**contained-but-not-closed** chain: 20 confirmed cases, last new confirmed case 2026-06-21, 0 admissions and
0 active contacts at the last reading, but no end-of-outbreak record in the repository and a dashboard frozen
for 56 days. Per the brief, a contained-but-not-closed chain still counts, so Uganda is forecast. No other
country is in the repository, and there are no medevac-only cases to exclude.

**Anchors** = the latest reliable cumulative confirmed figures per country, re-derived independently by the
validator:

| country | `anchor_date` | cases | deaths | naive CFR | basis |
|---|---|---|---|---|---|
| DRC | **2026-09-18** | **7,614** | **3,676** | 0.4828 | ledger head; both series present; SitRep #127; monotone against 09-17 |
| Uganda | **2026-07-28** | **20** | **2** | 0.1000 | dashboard as-of date; the series has not moved since |

**Horizons** — the next four weekly reporting week-endings on/after `forecast_date`. The week-ending day is
**Sunday** in this outbreak: verified from the prior rounds' horizon dates (2026-08-02 … 2026-10-11, all
Sundays) and re-derived in code by walking forward from `forecast_date` to the first `weekday() == 6`. `+0` is
`anchor_date`, so cumulative = anchor + running sum of weekly-new.

| horizon | `horizon_date` | weekday | days from DRC anchor | days from Uganda anchor | window length |
|---|---|---|---|---|---|
| +1 | 2026-09-27 | Sun | **9** | **61** | 9 d (Sat 09-19 … Sun 09-27) |
| +2 | 2026-10-04 | Sun | **16** | **68** | 7 d |
| +3 | 2026-10-11 | Sun | **23** | **75** | 7 d |
| +4 | 2026-10-18 | Sun | **30** | **82** | 7 d |

The DRC anchor is a **Friday**, so the +1 increment spans 9 calendar days containing **two Saturdays and two
Sundays**; §4.3 handles that with day-of-week weights (the window is worth 8.966 average days, 0.4% light).
Uganda's +1 increment spans **61** days — the whole stale-dashboard window plus one week. §7.2 handles that
explicitly.

---

## 3. Back-test of every prior round — 90% coverage is now 20/20 since 08-18, and the prior round is running low

`backtest.py` scores all 44 DRC cumulative rows from the prior CSVs whose horizon dates now lie inside the
ledger, on the **increment** (anchor-relative), which is what the model actually predicts:

| round | cases increment error | deaths increment error |
|---|---|---|
| 2026-07-28 | +34% … +46% | +29% … +36% |
| 2026-08-04 | −3% … −8% | −9% … −17% |
| 2026-08-11 | **−39% … −46%** | **−42% … −52%** |
| 2026-08-18 | +16% … +22% | +11% … +22% |
| 2026-08-25 | +5% … +20% | +12% … +20% |
| 2026-09-01 | −14% … −18% (+1, +2) | −7% … −12% (+1, +2) |
| 2026-09-08 | **−2.8%** (+1 only) | **−14.0%** (+1 only) |

| | mean signed increment error | 50% coverage | 90% coverage |
|---|---|---|---|
| cases +1 … +4 (n = 7/6/5/4) | +0.6 / +0.8 / +3.7 / +4.5 % | 0.43 / 0.33 / 0.40 / 0.50 | 0.86 / 0.67 / 0.60 / 0.50 |
| deaths +1 … +4 (n = 7/6/5/4) | −2.3 / −0.4 / +1.2 / +0.1 % | 0.43 / 0.17 / 0.40 / 0.25 | 0.86 / 0.83 / 0.80 / 0.75 |
| **overall (n = 44)** | **+0.8 %** | **0.36** | **0.75** |
| **rounds from 2026-08-18 onward (n = 20)** | — | **9/20 = 0.45** | **20/20 = 1.00** |

**The 2026-09-15 round, partially scored.** Its +1 horizon (2026-09-20) is two days past the ledger head, so
the back-test scores it pro-rata over the 6 of 8 days that have reported:

```
  2026-09-15  cases +1 (2026-09-20, 8 d): median increment 686;
              realised 6/8 days = 414 vs pro-rata 514   (-19.5%)
  2026-09-15 deaths +1 (2026-09-20, 8 d): median increment 328;
              realised 6/8 days = 201 vs pro-rata 246   (-18.3%)
```

The pro-rata is essentially day-of-week neutral here: the six reported days carry a DOW weight of 5.979 of the
window's 7.945, i.e. 75.3% against the 75.0% used. The two days still outstanding (Sat 09-19, Sun 09-20) are
*below*-average days, so the realised 8-day increment will very likely land near 414 + ~135 ≈ 550, some 20%
below the 686 median — inside that round's 90% band (lo90 531) but below its lo50 of 617.

Four conclusions, and they are the spine of this round:

1. **There is still no systematic level bias** (+0.8% overall on n = 44). The two large failures remain
   **direction** failures, in opposite directions: 07-28 extrapolated growth that stopped, 08-11 imposed a
   decline that never came.
2. **The 90% band is doing its job in the current regime: 20/20 since 08-18.** Overall 90% coverage of 0.75 is
   dragged down almost entirely by the 07-28 and 08-11 rounds, whose medians were 34–52% off and which no
   observation-noise term could have covered — that is the regime mixture's job (§5).
3. **The 50% band is now at 9/20 = 0.45 in the current regime, i.e. essentially nominal.** Last round the same
   statistic read 4/12; the newly-scored rows landed inside. There is therefore no longer a coverage-shortfall
   argument for holding the band open against the variance estimates. This round's widening (§4.3) rests on
   the estimates having actually risen.
4. **The last two rounds to be scored at +1 are both low, the newest sharply so.** 09-08's +1 was −2.8% on
   cases and −14.0% on deaths; 09-15's is running −19.5% / −18.3%. The specific thing that failed was last
   round's tilt to +0.70%/week and its regime re-weighting toward resurgence (0.25 → 0.32). Both are reversed
   here, and §4.2 keeps the reversal deliberately small.

*Sizing the +1 band against the realised record.* The seven scored +1 case-increment errors are +34.4, −3.3,
−46.4, +16.3, +20.0, −14.3, −2.8 %, an rms of **24.6%**; excluding the two direction failures the rms is
**13.3%**. This round's +1 increment has a modelled log-sd of **0.186**, so its 50% half-width is
0.674 × 0.186 = **12.6%** and its 90% half-width 1.645 × 0.186 = **30.7%** (in log terms). Against a true
error sd of 24.6% those deliver 50% coverage 0.39 and 90% coverage 0.79; against 13.3% they deliver 0.66 and
0.98. The realised +1 record across both metrics is 6/14 at 50% and 12/14 at 90%. The band is therefore
bracketing the truth from both sides and is left at the width the new variance estimates imply, with no
further override in either direction.

---

## 4. DRC — evidence and arithmetic

### 4.1 What the feed actually did

Exact 7-day windows on the **Friday grid** the new anchor imposes, no interpolation, both endpoints observed
cumulatives (`diag.py`, section D):

```
   window                 cases   deaths   deaths/cases
   2026-07-10 -> 07-17     +394    +221       0.561
   2026-07-17 -> 07-24     +808    +461       0.571     <- contains the 07-22 dump
   2026-07-24 -> 07-31     +599    +267       0.446
   2026-07-31 -> 08-07     +535    +295       0.551
   2026-08-07 -> 08-14     +634    +356       0.562
   2026-08-14 -> 08-21     +615    +334       0.543
   2026-08-21 -> 08-28     +487    +256       0.526
   2026-08-28 -> 09-04     +577    +272       0.471
   2026-09-04 -> 09-11     +591    +303       0.513
   2026-09-11 -> 09-18     +501    +239       0.477     <- anchor week
```

For continuity with the prior eight rounds, the same exercise on the **Saturday grid** (which is what those
rounds used, and which now stops one week short of the anchor) reads 546 / 651 / 569 / 527 / 563 / 596.

**Cases: a seven-week plateau whose newest week is its second-lowest.** 535 / 634 / 615 / 487 / 577 / 591 /
**501**. A log-linear regression on those seven weekly totals gives a slope of **−0.01433/week
(se 0.0200, t = −0.72)**; on the last six it is **−0.03220/week (se 0.0243, t = −1.33)**. Neither is
significant. The residual log-sd about the seven-point line is **0.106** — materially noisier than the 0.083
of the Saturday grid, because the Friday grid happens to isolate the two low weeks (487 at 08-28, 501 at
09-18) into windows of their own.

The honest weekly-scale test of the newest move: the last three Friday-grid totals are 577 → 591 → 501, a
slope of log(501/577)/2 = **−0.0707/week**; against a weekly residual log-sd of 0.0911 (§4.3) the standard
error is 0.0911/√2 = 0.064, so **t ≈ −1.10**. The single step 591 → 501 is −15.2%, i.e. −0.165 in logs against
a one-step sd of 0.129 — **z = −1.28**. Neither reaches significance. One low week is a low week.

What makes it more than that is the *coincidence of two independent readings*: deaths fell in the same week
(−21.1%), and the prior round's forward-looking +1 is running −19.5% against its own pro-rata (§3). Those are
not three pieces of evidence — they are largely the same six days seen three ways — but they do rule out a
transcription or day-of-week artefact.

**Deaths: the decline signal has re-formed and is now the stronger of the two.** 295 / 356 / 334 / 256 / 272 /
303 / **239**. The log-linear slope on the seven weekly totals is **−0.04140/week (se 0.0229, t = −1.81)**; on
the last six, **−0.06354/week (se 0.0268, t = −2.37)**. The contemporaneous weekly deaths/cases ratio reads
0.5514 / 0.5615 / 0.5431 / 0.5257 / 0.4714 / 0.5127 / **0.4770**; a linear regression on those seven gives
slope **−0.01401/week**, residual sd 0.0202, se 0.0056, **t = −3.68** — the single most statistically secure
trend anywhere in this ledger, and stronger than last round's −0.01657 at t = −2.94 despite being fitted on
one more point.

### 4.2 Growth: interval-censored fits over nine windows, both metrics

A quasi-Poisson log-linear model `log μ(t) = a + r·t` is fitted by Newton to the **daily increments**, with
multi-day reporting gaps handled exactly (a gap of *n* days contributes one observation of the summed
increment against the sum of the *n* modelled daily means). The 2026-07-22 dump step is excluded from every
fit. SEs are observed-information SEs inflated by the Pearson dispersion φ. Note that inside 42 days there are
now **no gaps at all**, so the 14- … 42-day fits are plain daily fits.

**Cases** (window ends at the anchor 2026-09-18):

```
   window  nobs  mu(09-18)     r/day    se(r)       t     phi   wk mult
       14    14      69.55   -0.0173   0.0095   -1.81    1.61     0.886
       17    17      69.39   -0.0177   0.0063   -2.80    1.30     0.884
       21    21      73.43   -0.0078   0.0057   -1.37    1.99     0.947
       24    24      75.19   -0.0045   0.0046   -0.98    1.89     0.969
       28    28      79.51   +0.0024   0.0040   +0.60    2.20     1.017
       35    35      75.56   -0.0027   0.0028   -0.99    2.14     0.981
       42    42      74.31   -0.0042   0.0023   -1.83    2.61     0.971
       49    48      77.21   -0.0017   0.0019   -0.89    2.82     0.988
       56    53      76.71   -0.0020   0.0016   -1.22    3.12     0.986
```

This is the mirror image of last round's table, which read +0.0140 at 14 days and +0.0120 at 21 days. The
long windows (35–56 d) are a narrow band of **−0.0017 … −0.0042/day**, none of them significant except 42 d at
t = −1.83; the 28-day window is the lone positive at +0.0024; and the two shortest are clearly negative
(17 d at t = −2.80). Leave-one-out at four window lengths shows none of this is one observation: 14 d base
−0.0173, LOO range **−0.0209 … −0.0138**; 21 d base −0.0078, LOO **−0.0122 … −0.0057**; 28 d base +0.0024, LOO
**+0.0003 … +0.0040**; 35 d base −0.0027, LOO **−0.0036 … −0.0014**.

Inverse-variance pooling of the 28-day fit (+0.0024 ± 0.0040) with the 14-day recency check
(−0.0173 ± 0.0095) gives **−0.00050/day (se 0.0037) = −0.35%/week**; pooling 28 d with 21 d gives
**−0.00092/day = −0.64%/week**. Both poolings are dominated by the 28-day window, which is the one window
that still contains the high-incidence fortnight of early September.

**Adopted growth centre: −0.0033/day (−2.29%/week)** — the mixture mean of §5. Its warrant:

* it is inside the long-window band (35/42/49/56 d: −0.0027, −0.0042, −0.0017, −0.0020; mean **−0.00265**);
* it is inside the weekly-total regression band (7-point −0.01433/week = −0.00205/day; 6-point −0.03220/week
  = −0.00460/day);
* it is **19% of the 14-day read** (−0.0173) and 19% of the 17-day read. Last round the adopted centre was
  18% of the pooled short-window read, in the opposite direction. The discipline is symmetric on purpose:
  §3's two catastrophic rounds both came from extrapolating the last fortnight, and M12 is the general form
  of the same point — a trend estimated over a few periods should be damped, not projected, because its
  persistence is exactly what is unknown.

**Deaths**, same procedure: 14 d **−0.0282 ± 0.0075** (t = −3.78, but φ = 0.49, i.e. under-dispersed and so
the SE is probably optimistic); 17 d −0.0061; 21 d −0.0114 ± 0.0070; 28 d −0.0024 ± 0.0044; 35 d
**−0.0079 ± 0.0031** (t = −2.60); 42 d **−0.0095 ± 0.0025** (t = −3.87); 49 d **−0.0061 ± 0.0020** (t = −3.01);
56 d −0.0032. Three of the four long windows are significantly negative and the shortest is the most negative
of all — the cleanest death-decline signal any round has seen. Inverse-variance pooling of 28 d with 14 d
gives **−0.00914/day (−6.20%/week)**. Deaths are nevertheless modelled off the ratio (§4.4) rather than their
own slope, which — as §4.4 shows — produces a *shallower* death decline than these fits imply, and is the
conservative choice given §3's record on death medians.

**Adopted level.** μ₀ = the anchor week's daily mean, **501/7 = 71.5714 cases/day** — a full Friday-to-Friday
week, therefore already day-of-week balanced, dump-free and gap-free. Cross-checks: fitted endpoints 69.39
(17 d) … 79.51 (28 d), i.e. a spread of **±6.8%** about 74.45 (last round: ±4.5% about 86.6); the last six
observed days average **69.0/day** (69.2 after DOW adjustment); the trailing 14-day mean is 78.0/day and the
21-day mean 79.5/day, both of them backward-looking averages that still contain the ~85/day fortnight.

The anchor week sits about **4% below** the centre of the fitted-endpoint cross-checks and about 4% *above*
the two shortest fits. It is therefore not obviously a low draw, but the possibility that it is one, combined
with a negative drift applied on top of it, is the main downside-overshoot risk in this round (§8 item 2).
`LEVEL_LOGSD` is raised to **0.095** to carry it.

For the deaths level, μ_D = **239/7 = 34.1429 deaths/day** (trailing 14-day mean 38.71).

### 4.3 Observation noise, day-of-week, and the dump term

**Weekly overdispersion.** The six most recent Friday-grid weekly case totals against the 42-day fitted means
give ratios 1.040 / 1.038 / 0.847 / 1.033 / 1.090 / 0.951 → **log-sd 0.0911** (last round: 0.0745). For
i.i.d. daily negative-binomial draws at μ = 71.57/day the weekly cv is
√(1/(7μ) + 1/(7k)) = √(0.001996 + 1/(7k)); matching 0.0911 gives **k_day ≈ 22.7**. **k_day = 18 is adopted**
(weekly cv ≈ 0.0997) — modestly noisier than the point estimate, because six weekly ratios identify a variance
badly. Last round's value was 20 against an estimate of 37, i.e. a large deliberate override; this round the
adopted value sits close to the estimate and the override is small.

**Day of week.** All **42** single-day steps in the last 42 days (there are no gaps and no dump in that
window) give Mon 0.962, Tue 0.999, Wed 1.077, Thu 0.937, Fri 1.092, Sat 1.044, **Sun 0.888**; grand mean
81.07/day. Sunday is clearly low and Thursday mildly so. With exactly 6 observations per weekday these are
noisy, so they are **shrunk 50% toward 1** and renormalised to mean 1: Mon 0.981, Tue 1.000, Wed 1.039,
Thu 0.969, Fri 1.046, Sat 1.022, **Sun 0.944**. This matters mainly for +1, whose 9-day window
(Sat 09-19 … Sun 09-27) contains **two Saturdays and two Sundays**: its DOW weight sums to
**8.966 "average days"** rather than 9, i.e. the window is 0.4% light.

**Bulk reclassification ("dump").** One event in 127 days (§1.2), so hazard **0.0080/day** — just above the
plain 1/127 = 0.00787 and well below a Jeffreys Gamma(1.5, 127) mean of 0.0118, discounted for the 58
dump-free days since. Size lognormal, median **280** (the observed excess was +296), log-sd **0.55** (a single
observation does not identify a spread; 0.55 spans ~115–680, and is documented as a judgement). Deaths
attached at a lognormal ratio, median **0.60**, log-sd 0.20, clipped to [0.20, 0.90] — the observed
within-step ratio was 0.640. P(≥1 event in the 30 days) = **0.213**. It is modelled as a **net addition**, not
a pull-forward, because the pool it draws from is large and, this week, visibly growing (below).

**The isolation stock is the week's one clear counter-signal.** `national_suspected_cases_in_isolation` ran
813–851 over 2026-09-05 … 09-10 and then **905 / 938 / 930 / 905** over 09-13 … 09-16 — a step of about +13%
in the stock of suspected cases held in isolation, in the same six days in which *confirmed* cases fell 15%.
A falling confirmation count with a rising isolation stock is exactly the signature of a
confirmation-throughput bottleneck rather than falling incidence, and it is the main reason the resurgence
weight is cut only to 0.24 rather than further, and why the upper tail is left long. It is not in the median,
because the same pattern is equally consistent with a genuine decline in confirmations combined with a
routine fluctuation in a stock that has ranged 619–938 over the last month.

### 4.4 Deaths: lag and ratio

**Lag.** Last round's L = 3 was chosen on a scan with unequal window counts per lag. This round the scan is
run on the **five windows available at every lag**, which is the like-for-like comparison:

```
   L = 0 : mean 0.5060  sd 0.0277  cv 0.055
   L = 1 : mean 0.4985  sd 0.0258  cv 0.052
   L = 2 : mean 0.4984  sd 0.0281  cv 0.056
   L = 3 : mean 0.4941  sd 0.0344  cv 0.070
   L = 4 : mean 0.4848  sd 0.0448  cv 0.092
   L = 5 : mean 0.4877  sd 0.0437  cv 0.090
   L = 7 : mean 0.4862  sd 0.0632  cv 0.130
   L =14 : mean 0.5013  sd 0.1003  cv 0.200
```

The ratio is again most stable at a **short** lag and degrades monotonically beyond ~3 days, but the ordering
inside 0–3 days has changed: L = 0/1/2 are indistinguishable (cv 0.052–0.056) and L = 3 is now clearly worse.
**L = 2 days is adopted**, as the middle of the indistinguishable set; the difference between 1, 2 and 3 moves
the +1 death median by under 1%. This is not a clinical lag; it is the lag between two *reporting* streams
driven by the same case investigations, and it is consistent with M2 (onset-to-death 7.5 ± 6.8 d) and M10
(pooled 9.3 d, 8.5–10.1) once the ~3.5 d onset-to-presentation delay (M6) and lab turnaround are already
inside the confirmation date.

**Ratio level.** Two routes, then blended. Both use the +1 window's damped mean offset of **4.904 days**
(Σ_{j≤k} 0.95^((j−1)/7) averaged over k = 1…9) and its DOW weight of 8.966 days.

*Route A — the empirical reported ratio.* The seven-point regression (§4.1) fits the anchor week at
**0.4784** (against 0.4770 observed), at a nominal time of anchor − 3.5 d. Carrying **half** the fitted
−0.01401/week slope forward the 8.0 days to the centre of the +1 window gives
0.4784 − 0.0070 × (8.0/7) = **0.4704**. Against a +1 case mean of
71.5714 × 8.966 × exp(−0.00330 × 4.904) = **631.7**, that is **297.2 deaths**.

*Route B — the death series' own extrapolation.* μ_D(anchor) = 239/7 = **34.1429/day**; pooled
r_D = −0.00914/day (§4.2). Over the +1 window:
34.1429 × 8.966 × exp(−0.00914 × 4.904) = **292.7**, an implied ratio of 292.7/631.7 = **0.4633**.
Single-window variants: 28-day fit 327.8, 35-day 301.4, 42-day 293.3, 21-day 292.4, 14-day 250.0 — range
**250–328**.

*Blend.* (0.4704 + 0.4633)/2 = **0.4669**. **ρ₀ = 0.470 is adopted**, marginally above the blend — the anchor
week's own observed L = 0 ratio is 0.4770 and its L = 2 ratio 0.448, and 0.470 sits between them. The
simulation's realised +1 death median is **301** at a realised weekly ratio of 0.471, i.e. the calibration
reproduces the blend.

**Ratio slope.** The fitted absolute slope −0.01401/week on a base of 0.4784 is **−2.93% relative per week**.
The model uses **β = −0.010 per week** (relative), i.e. **34% of the fitted slope**, plus a t₅-tailed slope
uncertainty of 0.026/week and a per-week residual log noise of 0.050 (the matched L = 2 cv is 0.056; the
residual sd about the fitted ratio line is 0.0202/0.5060 = 0.040). The shrinkage has two reasons: the case
path already declines at −2.29%/week, so the death path inherits most of the decline without any help from
the ratio; and the ratio has bounced before (0.4714 in the 08-28 week, back to 0.5127 the next week).

*What that adds up to.* The modelled death decline is −2.29% (cases) − 1.0% (ratio) ≈ **−3.3%/week**, against
the death series' own 7-week weekly regression of **−4.1%/week**, its 6-week regression of −6.4%/week, and its
pooled 28+14-day fit of −6.2%/week. The deaths median is therefore **shallower than every one of the deaths'
own trend estimates** — a deliberate conservatism, given that §3 shows death medians missing low as often as
high and the largest single miss this round (−14.0%, the 09-08 +1) was a death median that was too low.

**Why the ratio, and not the resolved CFR, drives deaths.** At 2026-09-16 (the last date with a recovered
figure): naive cumulative CFR 3,605/7,475 = 0.4823; resolved CFR D/(D+R) = 3,605/5,403 = **0.6672**;
unresolved C−D−R = **2,072**. The unresolved pool has grown in every one of the last four Wednesday-to-
Wednesday weeks — 1,622 (08-19) → 1,715 → 1,795 → 1,946 → **2,072** (09-16), steps of **+93 / +80 / +151 /
+126**, mean **+112.5/week** — because weekly resolutions (D+R = 411 / 468 / 449 / 407) persistently run
~95–150 below weekly incidence (504 / 548 / 600 / 533). 2,072/501 × 7 = **29.0 days** of mean
time-to-resolution — up from 22.9 last round — against M10's pooled **onset-to-recovery of 13.0 days
(10.4–15.7)** and onset-to-death of 9.3 days, and measured from *confirmation*, which is already days after
onset. So the pool is inflated by an administrative shortfall, most plausibly in **recovered** reporting
(weekly R has been flat at 141–182 while incidence ran 504–600). A naive steady-state argument —
"resolutions must catch up to incidence, so weekly deaths must rise to 0.667 × 501 ≈ 334" — would therefore be
reading a reporting backlog as epidemiology. It is **not** in the median. It is one of the two named reasons
the death upper tail is kept open to +45…+62% (§5; §8 item 4).

**Cumulative-CFR trajectory, for the band check.** 0.4403 (07-24) → 0.4412 → 0.4552 → 0.4691 → 0.4775 →
0.4814 → 0.4805 → 0.4832 → **0.4828** (09-18): it rose through August and has been flat within ±0.003 for five
weeks. Lag-shifted variants at the anchor: D/C(t−5) = 0.507, D/C(t−7) = 0.517, D/C(t−10) = 0.537,
D/C(t−14) = 0.564. Historical BDBV CFRs were ~25–55% (M6, M7), so the *reported* CFR here sits near the top of
the historical band whatever happens over the next month. The validator therefore requires the median
cumulative CFR to stay inside **[0.42, 0.52]** and the marginal weekly ratio inside **[0.35, 0.60]**, both
entirely data-derived from the tables above, and the extreme 5th/95th **corner** bracket inside
**[0.33, 0.62]** — the ceiling justified by the anchor's own **resolved** CFR of 0.667, the data-derived hard
ceiling on where a cumulative CFR could head. (The corner is a marginal-extremes construction — lowest-5%
cases paired with highest-5% deaths — with negligible joint probability; the simulation's *joint* implied
cumulative CFR at +4 is 0.462 / 0.480 / 0.497 at q05/q50/q95.)

---

## 5. Model specification

Daily reported new confirmed cases, day *k* = 1 … 30 after the anchor:

```
   log mu(k) = log(lvl) + sum_{j<=k} r * DAMP^((j-1)/7) + W(k) + log(DOW_k)

   lvl  ~ LogNormal( log 71.5714 , 0.095 )                        level, S4.2
   r    ~ 4-regime mixture, each component Normal(m, s) scaled by Student-t(5):
              0.40   plateau         m = -0.0025   s = 0.0055      (  -1.7 %/wk )
              0.29   decline onset   m = -0.0145   s = 0.0075      (  -9.7 %/wk )
              0.07   rapid control   m = -0.0330   s = 0.0090      ( -20.6 %/wk )
              0.24   resurgence      m = +0.0180   s = 0.0105      ( +13.4 %/wk )
            mixture mean  -0.00330 /day  (-2.29 %/wk),  sd 0.01755 /day
   DAMP = 0.95 per week                                 damped trend, M5 / M12
   W(k) = random walk, daily innovation sd 0.018        process / structural drift
   DOW  = shrunk, renormalised weekday multipliers      S4.3
   cases(k) ~ NegBin( mu(k), k_day = 18 )               weekly cv ~= 0.100, S4.3
   + Poisson(0.0080/day) bulk-reclassification events, size LogNormal(280, 0.55)
```

Deaths, per weekly window *w* = 0 … 3 (window 0 is the 9-day +1 window):

```
   rho_w   = 0.470 * exp( beta * w + eps_w ),  clipped to [0.15, 0.80]
   beta    = -0.010 + 0.026 * Student-t(5)     per week,  S4.4
   eps_w   ~ Normal(0, 0.050^2)                per week
   deaths in window w ~ NegBin( rho_w * (mean case path over the window lagged 2 d) / n_days,
                                k_day = 16.2 ),  summed over the window
   + the deaths attached to any dump, at ratio LogNormal(0.60, 0.20) in [0.20, 0.90]
```

Lagged days that fall before the anchor use the **observed** daily steps (09-17 = +66, 09-18 = +73), not the
modelled level. 200,000 draws, seed 20260922, pure-Python RNG (`random.Random`); quantiles are
linear-interpolated order statistics.

**Why a four-regime mixture rather than one growth rate.** M1/M4/M11: over 1–4 weeks the best-covering
forecasts come from ensembles over *trajectory shapes*, not from one fitted curve, and M11 in particular
selects on realised out-of-sample performance for an EVD outbreak in this same country. The weights are
argued, not fitted, and each is anchored on something in §4:

- **plateau, 0.40** (unchanged in weight; centre moved +0.0010 → −0.0025) — seven consecutive weekly totals
  with a regression slope of t = −0.72; every fit from 35 to 56 days reads −0.0017 … −0.0042/day with only one
  of the four nominally significant;
- **decline onset, 0.29** (was 0.22) — the 35/42/49-day death fits (−0.0079, −0.0095, −0.0061/day;
  t = −2.60, −3.87, −3.01), the 14- and 17-day case fits (−0.0173, −0.0177; t = −1.81, −2.80), the −4.1%/week
  fall in weekly death totals, and the −0.01401/week fall in the reported deaths/cases ratio at t = −3.68;
- **rapid control, 0.07** (was 0.06) — the shape a large EVD outbreak takes once the last chains break; nudged
  up because the 14-day death fit at −0.0282/day is already a third of the way to this regime's centre;
- **resurgence, 0.24** (was 0.32) — cut because the three-rising-weeks argument that justified 0.32 is broken
  and the 21/24-day case fits that were nominally significant positives (+0.0120, +0.0097) now read −0.0078
  and −0.0045. Kept as high as 0.24 because of the **isolation-stock step** (813–851 → 905–938 while
  confirmations fell, §4.3), the 14,673-strong investigation backlog at the last reading, and the 28-day case
  fit still reading +0.0024.

Student-t(5) tails and a mild 0.95/week damping (M5, M12) trim nothing material from the median while keeping
a −20%/week collapse or a +13%/week resurgence from compounding unchecked for a month.

**Selected implied probabilities** (200,000 draws, seed 20260922): P(weekly-new at +4 < half the anchor week's
501) = **0.078**; P(weekly-new at +4 > 1.5× the anchor week) = **0.164**; P(cumulative cases at +4 at or below
a permanently flat 71.57/day path, 9,761) = **0.532** — i.e. the forecast is a coin-flip against "the anchor
week repeats for a month", tilted very slightly to the downside, which is the honest reading of a seven-week
plateau whose newest week is low but not significantly so.

---

## 6. Results

### DRC — anchor 2026-09-18: 7,614 cases / 3,676 deaths

| metric / type | +1 (09-27, 9 d) | +2 (10-04) | +3 (10-11) | +4 (10-18) |
|---|---|---|---|---|
| **cases, new** median | **639** | **497** | **490** | **478** |
| 50% | 571 – 719 | 408 – 585 | 380 – 609 | 353 – 632 |
| 90% | 488 – 905 | 315 – 814 | 265 – 936 | 223 – 1,077 |
| **cases, cumulative** median | **8,253** | **8,750** | **9,240** | **9,718** |
| 50% | 8,185 – 8,333 | 8,613 – 8,923 | 9,016 – 9,529 | 9,394 – 10,152 |
| 90% | 8,102 – 8,519 | 8,447 – 9,266 | 8,741 – 10,119 | 8,990 – 11,127 |
| **deaths, new** median | **301** | **234** | **231** | **225** |
| 50% | 271 – 337 | 192 – 273 | 176 – 282 | 162 – 292 |
| 90% | 234 – 435 | 149 – 382 | 124 – 434 | 103 – 496 |
| **deaths, cumulative** median | **3,977** | **4,211** | **4,442** | **4,667** |
| 50% | 3,947 – 4,013 | 4,152 – 4,287 | 4,343 – 4,573 | 4,520 – 4,863 |
| 90% | 3,910 – 4,111 | 4,081 – 4,457 | 4,224 – 4,836 | 4,344 – 5,278 |

Normalised to seven days, the median weekly-new case path is **497 / 497 / 490 / 478**, against 501 in the
anchor week — a 4.6% fall over the month, i.e. the median is close to flat and the decline lives in the
regime mixture's lower half rather than in the central path.

90% band on the cumulative **increment**, as a percentage of the median increment:

```
              +1              +2              +3              +4
   cases    76% .. 142%    73% .. 145%    69% .. 154%    65% .. 167%
   deaths   78% .. 145%    76% .. 146%    72% .. 151%    67% .. 162%
```

and the 50% band on the same basis:

```
              +1              +2              +3              +4
   cases    89% .. 113%    88% .. 115%    86% .. 118%    85% .. 121%
   deaths   90% .. 112%    89% .. 114%    87% .. 117%    85% .. 120%
```

Last round's figures were 77–138 / 74–140 / 69–148 / 64–159 on cases, so the band is modestly wider on the
upside at every horizon and essentially unchanged on the downside — which is the right shape for a round whose
median moved *down* and whose main named risk (§4.3, §8 item 3) is on the upside.

In absolute terms the +4 cases `lo90` of 8,990 is an increment of 1,376 over 30 days, i.e. **45.9 cases/day**
sustained for a month; the `hi90` of 11,127 is 3,513, i.e. **117.1/day**. For deaths, the +4 `lo90` of 4,344
is 22.3/day (156/week) and the `hi90` of 5,278 is 53.4/day (**374/week**) — the latter comfortably covering
the 334/week that §4.4's steady-state resolution argument would imply.

Implied cumulative CFR along the median path: **0.4819 / 0.4813 / 0.4807 / 0.4802** (anchor 0.4828); the joint
simulated 5th–95th range is [0.473, 0.492] at +1 widening to [0.462, 0.497] at +4, and the (much more extreme)
marginal corner bracket is [0.459, 0.507] at +1 widening to [0.390, 0.587] at +4. Marginal weekly
deaths/cases along the median path: **0.471 / 0.471 / 0.471 / 0.471**, against 0.477 observed in the anchor
week and 0.471–0.562 over the previous six — a shrunk continuation of the fitted downtrend, not a new level.
The simulated weekly ratio spans 0.370–0.605 (5th–95th) at +1 and 0.334–0.632 at +4.

*Median convention.* The **cumulative** medians are the Monte-Carlo marginals. The **new** medians are the
successive differences of that median cumulative path, so that
`cumulative(+h) = anchor + Σ_{j≤h} new(+j)` holds exactly (the medians of right-skewed increments do not sum
to the median of their sum). The difference is small and is stated here for transparency: the marginal medians
of the weekly increments are cases **639 / 485 / 475 / 465** and deaths **301 / 227 / 220 / 214**, so the
reported +2…+4 new medians sit at roughly the 55th percentile of their own marginals. All 50%/90% bounds on
the new rows are the untouched marginal quantiles.

*Dump-term sensitivity* (60,000 draws, same seed, hazard set to zero): the +4 cases `hi90` falls
11,119 → **11,016** (−103), the +1 `hi90` 8,517 → **8,432** (−85), the +4 deaths `hi90` 5,275 → **5,188**
(−87), the +4 cases median 9,721 → **9,642** (−79) and the +4 deaths median 4,667 → **4,623** (−44).

### Uganda — anchor 2026-07-28: 20 cases / 2 deaths

| metric / type | +1 (09-27) | +2 (10-04) | +3 (10-11) | +4 (10-18) |
|---|---|---|---|---|
| cases, new | 0 (0–0; 0–**1**) | 0 (0–0; 0–**1**) | 0 (0–0; 0–**1**) | 0 (0–0; 0–**1**) |
| cases, cumulative | 20 (20–20; 20–**21**) | 20 (20–20; 20–**22**) | 20 (20–20; 20–**22**) | 20 (20–20; 20–**23**) |
| deaths, new | 0 (0–0; 0–**1**) | 0 (0–0; 0–**1**) | 0 (0–0; 0–**1**) | 0 (0–0; 0–**1**) |
| deaths, cumulative | 2 (2–2; 2–**3**) | 2 (2–2; 2–**3**) | 2 (2–2; 2–**3**) | 2 (2–2; 2–**3**) |

(format: median (50% band; 90% band))

---

## 7. Uganda — evidence and arithmetic

### 7.1 State at the anchor: a frozen ledger and, for an eighth week, a frozen dashboard

* Cumulative confirmed **20**, deaths **2**, recoveries 18, **current admissions 0**, **active contacts under
  follow-up 0**, 821/831 contacts completed 21-day follow-up, 604 alerts (594 verified), 3,525 persons tested,
  5,465 travellers screened, **15 imported / 5 local**.
* Last new confirmed case **2026-06-21** → **37** consecutive zero-case reporting days to the end of the
  series, **93 days** before `forecast_date`, **119 days** by +4.
* **M9's 42-day clock:** 2026-06-21 + 42 d = **2026-08-02**, now 51 days past. An end-of-outbreak declaration
  is overdue on the repository's own evidence and would freeze the ledger at 20/2 by construction. No such
  declaration is recorded in the repository, so the chain is treated as contained-but-not-closed.
* Realised CFR **2/20 = 0.10**, far below M6's 42% among hospitalised confirmed BDBV cases — consistent with
  early detection in a small imported cluster.
* **This week's only new Uganda information is again the absence of any.** The case CSV is byte-identical for
  an **eighth** week (md5 `9a836659afc9253d71abd0bc4ca76fe6`; last touched by the 2026-08-04 sync), every
  snapshot field is unchanged, `dashboard_as_of_date` is still 2026-07-28, and the sole diff in the whole
  `data/processed/uganda/` tree at the latest sync is `dashboard_updated_relative` rolling
  "Updated 49 days ago" → **"Updated 56 days ago"**.

That last line cuts both ways and remains the crux of the Uganda tail. It proves the **scrape is live** — the
pipeline polled the dashboard on schedule — but it also shows the **dashboard itself has not refreshed for
56 days**. So a Ugandan case occurring after 2026-07-28 would be visible in this feed only if the MoH resumed
publishing to that dashboard. Two consequences, both applied:

1. the 2026-07-28 → 09-18 window is treated as only **partially informative** about whether an event occurred
   (§7.2), rather than as 52 days of observed zeros; and
2. a **visibility factor** of **0.60** is applied to every event: P(a real event is reflected in *this* feed
   by the horizon). Last round's 0.62 is lowered by one further step, on the same reasoning as the previous
   three rounds: the only live-backend signal the early rounds leaned on (a revision of `total_persons_tested`
   at an unchanged as-of date) has now failed to repeat for **four** consecutive weeks.

**Median forecast: 0 new cases and 0 new deaths at every horizon; cumulative stays 20 / 2.** The whole
question is the upside.

### 7.2 Importation hazard — the upper tail

Calibrated on the in-repo record, with **DRC reported new confirmed cases** as the exposure metric:

| phase | window | DRC new confirmed | Uganda new confirmed | rate per source case |
|---|---|---|---|---|
| 1 — pre-hardening | 2026-05-14 → 06-21 | 1,048 − 8 = **1,040** | **20** | **0.019231** |
| 2 — hardened, PoE screening, **observed** | 2026-06-21 → 07-28 | 3,441.7 − 1,048 = **2,394** | **0** | zero-event evidence |
| 2 — hardened, **not observed** | 2026-07-28 → 09-18 | 7,614 − 3,441.7 = **4,172** | unknown | credited at **60%** |

(3,441.7 is the linear interpolation of the DRC cumulative at 2026-07-28, which the ledger brackets at
07-27 = 3,360 and 07-30 = 3,605.)

*Partial credit.* The hidden window is credited at **V_obs = 0.60** toward the zero-event evidence, and its
complement, **0.40 × 4,172 = 1,669 source cases**, is carried forward as *hidden exposure* inside the +1
window. This remains the single most consequential judgement in the Uganda block, and it is a deliberate
middle: crediting it at 1.0 ("no news = no case") would treat the same 4,172 source cases as both evidence and
exposure and would roughly halve the tail; crediting it at 0.0 would put P(a new reported case by +1) near
0.4, which no reading of a dashboard reporting 0 admissions and 0 active contacts supports.

```
   zero-event exposure  = 2,394 + 0.60 * 4,172            = 4,897 source cases
   Jeffreys Gamma(0.5, 4897)  : mean 1.021e-4 , 95th 3.922e-4
   rule of three over all 6,566 : 4.569e-4  -> the Jeffreys 95th is the TIGHTER bound,
                                               so the tail is not artificially inflated
   phase-1 rate x phase-2 exposure would have predicted 126.3 importations;  0 seen
```

Full model, simulated draw-by-draw **correlated with the DRC case path** (so a resurgent DRC epidemic raises
Uganda's exposure in the same draw):

* λ = the Jeffreys phase-2 posterior ("controls hold"), replaced in an **absorbing control-erosion**
  scenario by λ ~ Gamma(2, mean **1.374e-3** = the phase-1 rate ÷ 14), entered at cumulative probability
  **0.022 / 0.040 / 0.062 / 0.085** by +1 … +4 (the same ladder as the prior three rounds, deliberately *not*
  lowered despite 6,566 zero-event source cases and 93 case-free days, because a staler dashboard is a reason
  for caution, not confidence);
* exposure per window = that draw's DRC new confirmed cases, plus the 1,669 hidden source cases in +1;
* each event is visible with probability **0.60**;
* cluster size = index case + a branching process with NB offspring, mean **0.333** (Uganda's own 15 imported
  → 5 local) and **k = 0.18** (M8);
* CFR among new cases ~ Beta(2, 6): mean 0.25, 90% ≈ 0.06–0.52, straddling Uganda's realised 0.10 and M6's
  42%.

Resulting posterior probabilities (200,000 draws):

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| P(any new reported case **in that window**) | 0.133 | 0.042 | 0.049 | 0.055 |
| P(cumulative cases ≥ 21) | 0.133 | 0.159 | 0.187 | 0.216 |
| P(cumulative cases ≥ 22) | **0.048** | **0.062** | **0.078** | 0.097 |
| P(cumulative cases ≥ 23) | 0.027 | 0.035 | 0.044 | **0.057** |
| P(cumulative cases ≥ 24) | 0.017 | 0.023 | 0.029 | 0.038 |
| P(cumulative deaths ≥ 3) | **0.049** | 0.060 | 0.073 | 0.087 |
| P(any new reported death in that window) | 0.049 | 0.014 | 0.016 | 0.019 |

`hi50` (q75) for cumulative cases is **20** at every horizon because P(≥21) never reaches 0.25.
Cumulative-cases `hi90` = **21 / 22 / 22 / 23** are genuine q95 values. The +1 window carries ~4× the exposure
of any later window (1,669 hidden + ~639 forecast = 2,308, against ~490), which is why its per-window event
probability is much the largest.

### 7.3 Three declared floors, and why

Uganda's counts are single digits, so a 5% threshold lands on an integer boundary and a knife-edge decision
can hand back a row with *no* upside at all. The brief requires the upper bound to keep reflecting genuine
upside, so three bounds are **floored**, and each is declared here with the exact simulated numbers:

* **weekly-new cases `hi90` = 1** at all four horizons. The raw q95 is 1 at +1 and +4 (per-window
  P(≥1) = 0.133 and 0.055) but **0** at +2 and +3 (0.042 and 0.049, both just under 5%). Leaving those two at
  0 would also break the requirement that the band widen with the horizon. Reported as 1 throughout.
* **weekly-new deaths `hi90` = 1** at all four horizons. The raw q95 is **0** at every horizon
  (P(new death ≥ 1) = 0.049 / 0.014 / 0.016 / 0.019 — all below 5%). Reported as 1.
* **cumulative deaths `hi90` = 3 at +1.** The raw q95 is **2**: P(≥3) = **0.0490**, below 5% by 0.001.
  +2/+3/+4 clear the threshold on their own (0.060 / 0.073 / 0.087 → q95 = 3). Reported as 3 throughout.

All other Uganda values are untouched simulation quantiles.

---

## 8. Key assumptions, and where the data were too thin

1. **No turning point is imposed, in either direction.** The case median falls at −2.29%/week, which is far
   *above* (less negative than) the 14- and 17-day fits (−11.4%, −11.6%/week) and inside the band spanned by
   the long-window fits (−1.2% … −2.9%/week) and the weekly-total regressions (−1.4% … −3.2%/week). The deaths
   median falls ~3.3%/week, against death fits spanning −0.0024 to −0.0282/day and a deaths/cases ratio
   falling at −2.9% relative per week. Both medians therefore sit **inside** their own evidence and toward its
   flat end. That is the deliberate response to §3: the two rounds that failed badly (07-28, 08-11) both
   extrapolated the most recent fortnight aggressively, in opposite directions, and last round did so mildly
   and is running 19% high.
2. **The biggest single risk is that the anchor week is a low draw and the drift is applied on top of it.**
   501 is the second-lowest of the seven Friday-grid weeks and the grid's residual log-sd is 0.106; the 487
   week (08-21 → 08-28) was followed by 577 and 591. If 501 is the same kind of trough, then μ₀ = 71.57 is
   already ~5% low and a further −2.3%/week compounds the error to ~−12% by +4. Defence: the drift is small,
   the damping (M12) trims it further, `LEVEL_LOGSD` is raised to 0.095, and the +4 `hi90` of **11,127**
   (≈117 cases/day sustained for a month) is what covers being wrong about this. Symmetrically, if the 17-day
   fit is right, the +4 `lo90` of **8,990** (≈46/day) covers that.
3. **The isolation-stock step is a live upside signal that is deliberately not in the median.** Suspected
   cases in isolation rose from 813–851 (09-05 … 09-10) to **905–938** (09-13 … 09-16) in exactly the days
   when confirmed cases fell 15%. If confirmations are throughput-limited rather than incidence-limited, the
   fall reverses. It is not in the median because the stock has ranged 619–938 over the last month and a
   4-point step is not a trend, but it is why resurgence stays at 0.24 and why the upper tail is long.
4. **The unresolved-case pool still points upward and is deliberately not in the median.** 2,072 confirmed
   cases were neither dead nor recorded recovered at 2026-09-16, and the pool has grown in each of the last
   four weeks (mean +112.5/week). A steady-state argument (resolutions must eventually equal incidence;
   resolved CFR is 0.667) would put weekly deaths at ~334 rather than the 225–301 forecast here. §4.4 argues
   the shortfall is an administrative gap in **recovered** reporting rather than deferred deaths, on the
   grounds that 2,072/501 × 7 = 29.0 days exceeds M10's pooled onset-to-recovery of 13.0 days (10.4–15.7) and
   onset-to-death of 9.3 days (8.5–10.1) — and is measured from *confirmation*, which is later still. If that
   is wrong, deaths are low, which is why the deaths `hi90` runs to **+45…+62%** of the median increment and
   why the +4 deaths `hi90` of 5,278 corresponds to ~374 reported deaths/week sustained for a month.
5. **Reported confirmations are throughput-limited, and that is part of the target.** ~14,700 suspected cases
   were under investigation at the last reading (2026-08-05, now **44 days stale**). Because the target is
   *reported* confirmed counts, that backlog is modelled as an **upside** (the dump term, P = 0.213 over the
   horizon), not netted out. The suspected-case columns themselves have not reported since 2026-08-08, so this
   term rests on a six-week-old stock figure — the thinnest input in the DRC block.
6. **The four-day nowcast gap is not exploited.** 2026-09-19 … 09-22 have happened but are unreported, and
   there is no post-anchor observation to condition on. The +1 window is therefore genuinely 9 modelled days —
   one more than last round on both counts — and its band is wider than it would be with a floor. If
   09-19 … 09-22 run at the observed 09-13 … 09-18 DOW-adjusted rate (~69.2/day) the +1 median of 639 will
   prove ~3% high; if they run at the anchor week's 71.57/day it will prove roughly right.
7. **The level is taken as the rate at the anchor, not at the anchor week's centre.** All nine rounds have
   used this convention. With r now negative it makes the forecast about 1.2% *higher* than a centred version
   would be (exp(0.0033 × 3.5)); last round, with r positive, it made it ~0.4% lower. The bias is an order of
   magnitude inside the band and the convention is kept for cross-round comparability rather than corrected
   mid-series.
8. **The dump size distribution is one observation.** Hazard 0.0080/day is defensible from 1 event in 127
   days; median 280 is the observed excess; **log-sd 0.55 is a judgement, not an estimate.** §6's zero-hazard
   re-run quantifies the sensitivity: it moves the +4 `hi90` by about 1%.
9. **Deaths and cases are coupled more loosely in the model than in the data, on purpose.** The simulated
   weekly deaths/cases ratio spans 0.370–0.605 (5th–95th) at +1 and 0.334–0.632 at +4, while the *observed*
   ratio cv over the last seven weeks is 0.063. A tightly-coupled specification would give a much narrower
   simulated ratio. The wider coupling is kept because it is the deaths band that has to absorb assumption 4,
   and because the largest single miss in §3 (−14.0%, deaths, 09-08 +1) was a death median that was too low.
10. **The deaths lag is weakly identified.** L = 0, 1 and 2 are statistically indistinguishable on five
    matched windows (cv 0.052–0.056) and last round's preferred L = 3 has fallen to 0.070. The choice of L = 2
    moves the +1 death median by under 1%; it is recorded as a re-read, not a discovery.
11. **Uganda: everything rests on a 56-day-old dashboard.** The V_obs = 0.60 partial credit (§7.2) and the
    visibility factor 0.60 are argued, not estimated, and they move the tail by a factor of ~3 between their
    plausible extremes. No in-repo evidence discriminates between them. Consequently the Uganda rows should be
    read as *"the median is solid; the exact height of the tail is not"*. The median is solid for a reason
    independent of all of this: with 0 admissions, 0 active contacts, 821/831 contacts cleared and M9's clock
    expired on 2026-08-02, every plausible parameterisation puts P(≥21 reported cases) well under 0.5 at every
    horizon.
12. **The Uganda new-case CFR is a prior, not an estimate.** Beta(2, 6) is chosen to straddle Uganda's
    realised 2/20 = 0.10 and M6's 42% among hospitalised confirmed BDBV cases. With ~0.05 probability of any
    new case at all by +4, the data are far too thin for anything better; this is flagged rather than
    defended.
13. **Uganda's phase-1 rate is not used for the median and would be absurd if it were.** 0.019231 per DRC
    source case applied to the 6,566 phase-2 source cases predicts **126.3** importations against 0 observed.
    It enters only as the anchor for the erosion scenario's mean (÷14).
14. **Scripts are not in the repository this round.** Per the run instruction only the CSV and this document
    were written. §5 states the model completely — level, mixture, damping, random walk, DOW, NB dispersion,
    dump, ratio, lag, seed and draw count — so the numbers are reproducible from this document alone, but the
    exact code is not under version control with the forecast.

---

## 9. Self-check

`selfcheck.py`, run against the emitted CSV alone and re-deriving both anchors from `data/processed/` by its
own rules: **436 checks, all pass.**

| requirement | result |
|---|---|
| header matches the required schema, and is identical to `2026-09-15_full.csv` | pass |
| 32 rows; **16 per country**; one row per country × metric × type × horizon; same row ordering as the prior file | pass |
| `metric ∈ {cases,deaths}`, `type ∈ {new,cumulative}`, `horizon ∈ {+1..+4}` | pass |
| all values non-negative integers | pass |
| `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 32 rows | pass |
| 50% and 90% widths non-decreasing with horizon on all 16 series; **strictly** increasing on all 8 DRC series | pass |
| `horizon_date` = the next four Sunday week-endings on/after `forecast_date` (re-derived, not copied) | pass — 09-27, 10-04, 10-11, 10-18 |
| `anchor_date` and `days_from_anchor` consistent with the independently re-derived anchors | pass — DRC 9/16/23/30 from 2026-09-18; Uganda 61/68/75/82 from 2026-07-28 |
| every cumulative bound ≥ anchor | pass |
| cumulative median = anchor + running sum of the new medians, both metrics, both countries | pass |
| implied cumulative CFR (median path) inside the data-derived [0.42, 0.52] | pass — 0.4819 / 0.4813 / 0.4807 / 0.4802 |
| implied marginal weekly deaths/cases inside [0.35, 0.60] | pass — 0.471 / 0.471 / 0.471 / 0.471 |
| CFR corner brackets (lo90 D ÷ hi90 C, hi90 D ÷ lo90 C) inside [0.33, 0.62] | pass — [0.459, 0.507] at +1 … [0.390, 0.587] at +4 |
| source ledgers non-decreasing (data integrity) | pass |
| implied *R* from the median weekly case path, gamma generation interval mean 15.3 sd 9.3 (M2, corroborated by M10's 15.4) inside [0.75, 1.15] | pass — **0.985 / 1.000 / 0.969 / 0.947** |
| every outbreak figure traces to `data/processed/`; every method parameter traces to M1–M12 | pass, §1 |

*R sanity check in full.* With a gamma generation interval of shape (15.3/9.3)² = 2.7066 and scale
9.3²/15.3 = 5.6529 (M2), `R = (1 + r·scale)^shape`. The median weekly case path (+1 normalised from 9 days to
7: 497 / 497 / 490 / 478 against the anchor week's 501, with window centres at −3.5, +4.5, +12.5, +19.5,
+26.5 days) gives r = −0.00100, 0.00000, −0.00203, −0.00355 /day across the four steps and **R = 0.985,
1.000, 0.969, 0.947** — a forecast sitting just below the epidemic threshold, which is what a seven-week
plateau with a low newest week means. The growth mixture's four regime centres map to R = **0.962**
(plateau), **0.793** (decline onset), **0.572** (rapid control) and **1.300** (resurgence).

---

**Scope reminder.** This document and `forecasts/numbers/2026-09-22_full.csv` forecast **reported confirmed
counts** and nothing else. They do not forecast curve-shape change, cross-border spillover, or true burden net
of under-ascertainment.
