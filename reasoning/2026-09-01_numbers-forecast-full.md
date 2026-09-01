# Four-week-ahead count forecast — 2026 Bundibugyo EVD outbreak (DRC + Uganda)

**forecast_date:** 2026-09-01 (Monday)
**Output CSV:** `forecasts/numbers/2026-09-01_full.csv` — 32 rows = 2 countries × 2 metrics × 2 types × 4 horizons
**Scripts:**

- `scripts/numbers_forecast_diagnostics_2026-09-01.py` — data-quality screen, metadata-anchored **label repair** of the garbled scraper rows, artifact scan, interval-censored growth regression, CFR / lag / dispersion / staleness reads, Uganda evidence, back-test of the 2026-08-25 forecast
- `scripts/numbers_forecast_growth_2026-09-01.py` — growth refit using the two **post-anchor** observations the feed has already published, inverse-variance pooling of the case and death reads, leave-one-out robustness, day-of-week screen, weekly totals, R sanity table
- `scripts/numbers_forecast_2026-09-01.py` — the 200,000-draw Monte-Carlo forecast and CSV emission (seed 20260901)
- `scripts/numbers_forecast_selfcheck_2026-09-01.py` — an **independent** validator that re-derives both anchors and both reported floors from `data/processed/` by its own rules and checks every constraint against the emitted CSV alone

**Target.** *Reported* **confirmed** cumulative cases and deaths, and the weekly increments, as they will
stand in the national reporting feeds at each horizon date. This is a forecast of **reported counts only**.
It is not a forecast of curve-shape change (`forecasts/turning_points/`), of cross-border spillover
(`forecasts/spread/`), or of true burden net of under-ascertainment (`forecasts/underreporting/`).

**Prior.** `reasoning/2026-08-25_numbers-forecast-full.md` + `forecasts/numbers/2026-08-25_full.csv` were read
as a prior and back-tested (§3). Its architecture (damped growth + Monte-Carlo ensemble; metadata-driven label
repair; Jeffreys importation hazard for Uganda) is retained. **Three things change and none is copied:** the
reported curve has now turned down on both metrics rather than merely flattening, so the level steps from
87.0 to **74.0** cases/day and the growth centre from −0.005 to **−0.014**/day; the two already-published
post-anchor days are **conditioned on** rather than merely used as floors, which is what makes the +1 window
narrower than the +2 window before the width rule fires; and Uganda's dashboard produced **no** backend change
this week, reversing the one piece of "live feed" evidence the prior leaned on.

---

## 1. Sources

### 1.1 Outbreak figures — repository only

| Item | File | Provenance |
|---|---|---|
| DRC daily cumulative confirmed cases / deaths / recovered / suspected / isolation / under-investigation, 2026-05-14 → **2026-08-30** (100 rows) | `data/processed/DRC_numerical_data_daily.csv` | INSP RDC daily SitReps. `DRC_numerical_data_daily_metadata.json` names the authoritative GitHub mirror `https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/` — head **2026-08-28 → 5,945 cases / 2,862 deaths / 1,327 recovered / 896 in isolation** — plus **16** dates served by an INSP-website *grid scraper* fallback (e.g. SitRep #108 `https://insp.cd/sitrep-n108-mvebdb-30-08-2026/`, #107 `https://insp.cd/sitrep-n107-mvebdb-29-08-2026/`) |
| Uganda daily new/cumulative confirmed cases, 2026-05-15 → **2026-07-28** (66 rows, byte-identical for a **fifth** consecutive week: md5 `9a836659afc9253d71abd0bc4ca76fe6`) | `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda MoH dashboard |
| Uganda snapshot (deaths, recoveries, admissions, contacts, imported/local split, testing, screening) at 2026-07-21 and **2026-07-28** | `data/processed/uganda/numerical_data_uganda_numerical_values.csv`, `numerical_data_uganda_metadata.json` | Uganda MoH dashboard |
| Evidence that INSP SitReps get revised/superseded | `data/processed/outdated_INSP_reports.csv` (3 supersessions) | — |

Both feeds are **national-authority** sources (INSP RDC; Uganda MoH), so no WHO-vs-aggregator reconciliation
was required and none was performed. Anchors are kept **per country** and never mixed.
**No current-outbreak figure in this document or in the CSV comes from the web.**

*Revision check.* `git diff 718f267~1 718f267 -- data/processed/` shows **nine appended DRC rows
(2026-08-22 … 08-30) and no back-revision of any existing DRC value**. The 2026-08-22 row was *upgraded from
scraper to mirror* and came back as `5514, 2642, 1200, 808` — which **confirms last week's repair of that row
exactly** (it had been stored as `C=2642, R=1200` and was repaired to `D=2642, R=1200`). Uganda: nothing
changed at all except `dashboard_updated_relative`, "Updated 28 days ago" → **"Updated 35 days ago"**; last
week's one-off revision of `total_persons_tested` (2,482 → 3,525) did **not** repeat. §7.1 draws the
consequence.

### 1.2 Data-quality screen — the scraper mislabels the SitRep tiles, and how the garbling was repaired

The combined DRC file is fed by **two paths**: the GitHub mirror of the INSP SitRep tables (authoritative,
labels correct) and an INSP-website *grid* scraper used only for dates the mirror lacks. The scraper assigns
dashboard tiles to indicator names **by position**, and the position order is not stable, so on those rows the
*values* are trustworthy but the *labels* are not. The metadata block names exactly which dates went through
the scraper — **16 of the file's 100 rows**: 2026-07-12, 07-14, 07-21, 07-24, 08-05, 08-06, 08-12, 08-13,
08-14, 08-16, 08-18, 08-21, 08-23, 08-27, 08-29, **08-30**. Fifteen of those carry at least one
cases/deaths/recovered value (2026-08-05 carried only `under_investigation` and needs no repair).

This is the garbling flagged in the run context. The row `DRC,2026-08-30,39,,6100,...` stores **39** in the
cases column and **6100** in the recovered column; `insp_fallback` in the metadata confirms the scraper found
only two grid indicators on SitRep #108 and labelled them `national_cumulative_confirmed_cases: "39"` and
`national_cumulative_recovered_cases: "6100"`.

**The repair rule** (applied only to the 16 metadata-declared scraper dates, never to a mirror row): the three
cumulative confirmed series C/D/R are non-decreasing and satisfy C ≥ D and C ≥ R; take the row's reported
values as an **unordered multiset** and assign them to slots so as to minimise relative distance to the value
each slot would have by interpolation between its nearest bracketing **mirror** observations (forward
extrapolation at the trailing 12-day mirror rate past the mirror head), subject to those hard constraints and
to monotonicity against the nearest accepted neighbours. A value whose best relative distance exceeds **25%**
fits no slot and is **dropped** rather than forced into the ledger; a slot with no value stays missing.

```
   date        stored as                    repaired to               dropped   source
   2026-07-12  C=1963 D=719  R=333          unchanged                 -         scraper
   2026-07-14  C=2073 D=796  R=377          unchanged                 -         scraper
   2026-07-21  C=2536 D=1033 R=506          unchanged                 -         scraper
   2026-07-24  C=3075 D=1354 R=556          unchanged                 -         scraper
   2026-08-06  C=5    D=53   R=3            all three DROPPED         3,5,53    scraper
   2026-08-12  C=4665 D=634  R=2184         C=4665 D=2184             634       scraper
   2026-08-13  C=4727 D=749  R=2214         C=4727 D=2214             749       scraper
   2026-08-14  C=4843 D=777  R=2272         C=4843 D=2272             777       scraper
   2026-08-16  C=5021        R=1061         unchanged                 -         scraper
   2026-08-18  C=5208        R=2476         C=5208 D=2476             -         scraper
   2026-08-21  C=2606        R=5458         C=5458 D=2606             -         scraper
   2026-08-23  C=2680        R=1215         D=2680 R=1215             -         scraper
   2026-08-27  C=2824        R=1318         D=2824 R=1318             -         scraper
   2026-08-29  C=2911        R=1366         D=2911 R=1366             -         scraper
   2026-08-30  C=39          R=6100         C=6100                    39        scraper
```

**The 2026-08-30 row specifically.** Expected values at 08-30 by forward extrapolation from the mirror head
(2026-08-28) at the trailing 12-day mirror rates are **C ≈ 6,097.7**, **D ≈ 2,942.4**, **R ≈ 1,369.9**.
`6100` is **0.04%** from the cases expectation and 107% / 345% from the deaths and recovered expectations, so
it takes the cases slot. `39` is 97–99% away from every slot — it cannot be cumulative recovered (that stood
at 1,366 the day before, so 39 would be a decrease of 1,327) and it cannot be cumulative cases or deaths for
the same reason — so it is **dropped**. It is most likely a *new-cases-in-24-h* or similar single-day tile
the grid scraper picked up in place of a cumulative one; nothing in the repository identifies it, so no use
is made of it. (For the record, if it were "new deaths in 24 h" it would sit exactly on the recent daily
death step of 35–49; that coincidence is noted and **not** relied on.) The same logic recovers 2026-08-29:
expectations C ≈ 6,021.4 / D ≈ 2,902.2 / R ≈ 1,348.5, so the stored `C=2911, R=1366` becomes **D=2911,
R=1366** with nothing dropped.

Ten of the fifteen repairable rows needed relabelling, five needed none, and **seven values were discarded**
(three of them the whole of the 2026-08-06 row, plus 634 / 749 / 777 and the 39 above).

Controls that the rule is not over-firing:

* **5 of the 15 repairable scraper rows need no repair at all**, including two of the four two-value rows.
* The repaired C/D/R series have **zero monotonicity violations** over 95/96/81 accepted observations.
* The rule reproduces last week's hand-diagnosed 08-12/13/14 transposition from a general principle, and this
  week the mirror **caught up to 08-22 and confirmed the previous round's repair of that row exactly**
  (`D=2642, R=1200`) — direct, out-of-sample evidence that the approach works. The same happened the week
  before for 08-15.

**2026-08-06 is rejected for the fourth week.** It is still the only row where confirmed deaths exceed
confirmed cases (`5 cases / 53 deaths` between 3,973 and 4,209). With the empty 2026-08-05 and the missing
08-07 this leaves the **2026-08-04 → 08-08 reporting hole**, now 24 days behind the anchor. It no longer
drives the level, but it is why every fitting window of 24 days or more (§4.2) reads ≈ 0 growth and is
discarded.

**Outlier scan** (step rate > 3× the ±4-day local median rate **and** excess > 100), run on the repaired
series: exactly one flag in the whole 109-day record, **2026-07-22** (+369 cases / +236 deaths against local
medians 72.5 / 37.0; excess **+296 / +199**; within-step CFR 0.640). It is kept in the anchor — the anchor is
the *reported* figure — and removed from every growth and CFR estimate. **37 dump-free days** have now passed.

**Reporting completeness.** In the last 40 days there are 5 gap-steps in the cases series (2026-07-27→07-30,
08-04→08-08, 08-22→08-24, 08-26→08-28, 08-28→08-30). The last three are ordinary 2-day steps bounded at both
ends by reported cumulatives — no incidence is missing from them, only the daily resolution — and they are
handled exactly by the interval-censored fit. **Every one of the 23 calendar days from 2026-08-08 to 08-30
carries a usable cases or deaths figure**, with no hole and no dump; that is the stretch the level and trend
are read from, and it is the cleanest such stretch in the record.

### 1.3 Method / parameter sources — web only, no outbreak counts taken

**Re-verified this week (accessed 2026-09-01):**

| # | Source | What is used |
|---|---|---|
| M1 | WHO Ebola Response Team, *Ebola Virus Disease in West Africa — The First 9 Months of the Epidemic and Forward Projections*, **NEJM 2014;371:1481–95**. <https://www.nejm.org/doi/full/10.1056/NEJMoa1411100> | Re-verified: **mean serial interval 15.3 ± 9.3 days**, "the same as the estimated mean generation time", from 3,343 confirmed and 667 probable cases; **CFR 70.8%** among persons with known clinical outcome. The SI is used as the generation interval (damping timescale §4.4, R check §6); 70.8% benchmarks the resolved-case CFR read in §4.5. |
| M2 | Wallinga J. & Lipsitch M., *How generation intervals shape the relationship between growth rates and reproductive numbers*, **Proc R Soc B 2007;274(1609):599–604**. The gamma-GI closed form is quoted verbatim as eq. 2.2 of Green W.D., Ferguson N.M., Cori A., *Inferring the reproduction number using the renewal equation in heterogeneous epidemics*, **J R Soc Interface 2022;19(188):20210429**, doi:10.1098/rsif.2021.0429 <https://pmc.ncbi.nlm.nih.gov/articles/PMC8965414/> | Re-verified: for a gamma generation interval with shape *a* and **rate** *b*, `R = ((r + b)/b)^a = (1 + r/b)^a`. With M1's 15.3 ± 9.3 d: a = (μ/σ)² = **2.7066**, b = μ/σ² = **0.17690 d⁻¹**. Plausibility check on r only (§6). |
| M3 | Viboud C., Simonsen L., Chowell G., *A generalized-growth model to characterize the early ascending phase of infectious disease outbreaks*, **Epidemics 2016;15:27–37**. <https://pmc.ncbi.nlm.nih.gov/articles/PMC4903879/> | Re-verified: GGM `C′(t) = r·C(t)^p`; for the West-African EVD districts **mean p = 0.59, range 0.14–0.97**; "sub-exponential growth is a common phenomenon, especially for pathogens that are not airborne". Justifies damping rather than constant-r extrapolation. |
| M5 | Funk S. *et al.*, *Assessing the performance of real-time epidemic forecasts: a case study of Ebola in the Western Area region of Sierra Leone, 2014-15*, **PLOS Comput Biol 2019;15(2):e1006785**. <https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1006785> | Re-verified: "good probabilistic calibration was achievable at short time horizons of one or two weeks ahead but model predictions were increasingly unreliable at longer forecasting horizons". Supports the strong widening at +3/+4 and the caveat in §8.13. |
| M6 | MacNeil A., Farnon E.C., Wamala J.F., Okware S., Cannon D.L., Reed Z., *et al.*, *Proportion of Deaths and Clinical Features in Bundibugyo Ebola Virus Infection, Uganda*, **Emerg Infect Dis 2010;16(12):1969–72**. <https://wwwnc.cdc.gov/eid/article/16/12/10-0627_article> | Re-verified, and this week taken from the primary paper rather than the CDC outbreak table: "Of the 43 cases confirmed from acute-phase samples, 17 deaths occurred, for a **proportion of 40%**", against Zaire 80–90% and Sudan 50%; the authors caution the 40% may partly be an artifact of which cases were laboratory-confirmed. Outer CFR sanity band only. |
| **M14** *(new)* | Farooq Z., Sjödin H., Rocklöv J., Brännström Å., *Improving case fatality ratio estimates in ongoing pandemics through case-to-death time distribution analysis*, **Sci Rep 2025;15:5402**, doi:10.1038/s41598-025-89441-y. <https://pmc.ncbi.nlm.nih.gov/articles/PMC11825655/> | The naive ratio of cumulative deaths to cumulative cases "fails to account for the essential time lag between case confirmation to death" and therefore **understates** the CFR during an ongoing outbreak; distributed-delay estimators converge 7–45 days earlier. Used as the formal reason the **incremental** endpoint-bounded CFR (0.529) and the **resolved-case** CFR (0.683) — not the naive cumulative 0.481 — are what drive the death model (§4.5). |

**Carried forward from the 2026-08-25 round, not re-fetched this week** (each was verified then; nothing in
this week's data changes what is taken from them): **M4** Viboud *et al.*, *The RAPIDD ebola forecasting
challenge*, Epidemics 2018 <https://www.sciencedirect.com/science/article/pii/S1755436517301275> — ensembles
beat individual models, no relationship between model complexity and accuracy, the best short-term models were
reactive few-parameter models fitted to a short recent window; **M7** CEPI, *Bundibugyo virus — what it is and
what it is not* <https://cepi.net/bundibugyo-virus-what-it-and-what-it-not> — historical BDBV CFR 30–50%, **no
licensed vaccine**, hence no ring-vaccination brake and no engineered truncation; **M8** Lau M.S.Y. *et al.*,
PNAS 2017;114(9):2337–42 <https://www.pnas.org/doi/10.1073/pnas.1614595114> — EVD offspring dispersion
k ≈ 0.37, giving the Uganda cluster k = 0.40; **M9** Hanley & Lippman-Hand, JAMA 1983;249:1743–5 — rule of
three; **M10** WHO criteria for declaring the end of an EVD outbreak — **42 days = twice the 21-day maximum
incubation period** <https://www.who.int/docs/default-source/inaugural-who-partners-forum/who-recommended-criteria-for-declaring-the-end-of-the-ebola-virus-disease-outbreak.pdf>;
**M11** nowcasting / right-truncation (NobBS, McGough *et al.*, PLOS Comput Biol 2020
<https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7162546/>) — motivates fitting interval-censored increments
rather than a gap-interpolated daily series; **M12** Liyanage *et al.*, Viruses 2025;17(4):496 — practical
identifiability of Richards/GLM requires a complete ascending **and** plateau phase, hence no final-size model
is fitted here; **M13** Chowell *et al.*, Epidemics 2018;22:62–70 — the generalized Richards turning point is
a *fitted* quantity, never imposed.

---

## 2. Framing

**Affected countries (both included): DRC and Uganda.**

* **DRC** — active transmission, and now **declining on both reported metrics**. Included.
* **Uganda** — included as a **contained-but-not-closed** chain, not an excluded medevac/imported-only record:
  the MoH snapshot shows **15 imported and 5 locally acquired** among 20 confirmed, i.e. genuine autochthonous
  transmission occurred, with 2 deaths. Transmission is interrupted (last new confirmed case **2026-06-21**;
  0 current admissions; 0 active contacts; 821/831 contacts completed 21-day follow-up). The 42-day clock
  (M10) expired **2026-08-02**; at `forecast_date` it is **72 days** since the last case and **98 days** by
  +4. The repository contains no end-of-outbreak field, so the chain is treated as open but forecast at its
  frozen level.
* **Excluded:** none. `data/processed/` contains no other country.

**Anchors.** The repaired ledger runs to 2026-08-30 (cases) and 2026-08-29 (deaths), but both of those are
*scraper* rows whose labels had to be repaired and which the mirror has not yet confirmed. The anchor is the
newest date on which **both** metrics come from the authoritative mirror at their stored labels:

| Country | anchor_date | cumulative confirmed cases | cumulative confirmed deaths | naive cumulative CFR |
|---|---|---|---|---|
| DRC | **2026-08-28** (Friday) | **5,945** | **2,862** | 2862/5945 = **0.4814** |
| Uganda | **2026-07-28** (Tuesday) | **20** | **2** | 0.10 |

Recovered at the DRC anchor is 1,327, so the **CFR among resolved cases is 2862/(2862+1327) = 0.6832**.

The already-published post-anchor figures — **6,100 cases (2026-08-30)** and **2,911 deaths (2026-08-29)** —
are not discarded, and this week they do more work than last week. They enter three ways:

1. as **evidence** on the current level and trend (§4.2, §4.3);
2. as **hard lower floors** on every DRC cumulative bound, since a forecast may not fall below a figure
   already published (neither floor binds: the tightest lower bound, +1 `lo90`, is 6,412 / 3,104);
3. as a **conditioning head** inside the +1 window: the +1 window is 2026-08-29 … 09-06, and its first two
   days already contributed **+155 cases** and its first day **+49 deaths**. Those increments are held at
   their reported values and only the remaining 7 days (cases) / 8 days (deaths) are simulated. This is the
   main reason the +1 interval is materially narrower than it would otherwise be.

**Horizons.** Week-ending day verified as **Sunday**: every prior round in `forecasts/numbers/` used Sunday,
and 8 of the 9 Sundays from 2026-07-05 to 08-30 carry a same-day cases record in the feed (the exception,
2026-08-23, is a scraper row that carried deaths and recoveries but no cases). `forecast_date` 2026-09-01 is a
Monday, so the first week-ending Sunday on/after it is 2026-09-06.

| horizon | horizon_date | weekday | days_from_anchor (DRC) | days_from_anchor (Uganda) |
|---|---|---|---|---|
| +1 | 2026-09-06 | Sunday | **9** | **40** |
| +2 | 2026-09-13 | Sunday | 16 | 47 |
| +3 | 2026-09-20 | Sunday | 23 | 54 |
| +4 | 2026-09-27 | Sunday | 30 | 61 |

`+0` = anchor_date, so `cumulative(+k) = anchor + Σ new(+1..+k)`. The DRC anchor is a **Friday**, so the DRC
`+1` window is **9 days** (2026-08-29 … 09-06) and +2/+3/+4 are clean 7-day weeks — the +1 `new` row is
therefore not directly comparable with the others; §5 gives 7-day equivalents. Uganda's anchor is 35 days
old, so its +1 window is 40 days and already contains **2,503 DRC confirmed cases reported 2026-07-28 →
08-28** as fixed, known importation exposure (DRC cumulative at 07-28 interpolated as 3,441.7 between
07-27 = 3,360 and 07-30 = 3,605).

---

## 3. Back-test of the 2026-08-25 forecast — the prior over-forecast by ~17% on the increment

The prior anchored on 2026-08-20 (5,375 / 2,557) and its +1 was **2026-08-30**, which the feed has now
reached for cases. Observed 2026-08-30 = **6,100** cases (repaired scraper row). Deaths at 08-30 are not
reported; nowcasting from 2026-08-29 (2,911) at the trailing 6-day rate of 38.50/day gives **≈ 2,950**.

| DRC, cumulative @ 2026-08-30 | forecast median | 50% | 90% | actual | error | inside? |
|---|---|---|---|---|---|---|
| confirmed cases | 6,245 | 6,138–6,377 | 6,011–6,681 | **6,100** | **−145 (−2.3%)** | 50% ✗, **90% ✓** |
| confirmed deaths | 3,029 | 2,969–3,105 | 2,898–3,303 | **≈2,950** | **−80 (−2.6%)** | 50% ✗, **90% ✓** |

On the increment — what the model actually forecast over its 10-day +1 window — realised/forecast was
**725/870 = 0.833** (cases) and **392/472 = 0.832** (deaths). Cases and deaths missed by the *same* factor,
which says the error was in the **level and trend**, not in the CFR: the prior adopted I₀ = 87.0 cases/day at
2026-08-20 and the realised average over 08-20 → 08-30 was **72.5/day**.

**Error history on the weekly-new case increment: 0.744 (2026-07-28 round), 0.848 (08-04), 1.771 (08-11),
0.921 (08-18), 0.833 (08-25).** Geometric mean **0.970**, median 0.848 — so there is no *persistent* bias to
correct, but four of the five rounds over-forecast and the one large miss in the other direction (08-11) is
fully explained by a reporting hole being read as a turn. The log-sd of those five ratios is **0.345**
(0.092 excluding the 08-11 artifact round).

**Interval coverage on the +1 cumulative confirmed-case row, read off the five prior reasoning documents'
own back-test tables:**

| forecast round scored | +1 date | error | 50% | 90% |
|---|---|---|---|---|
| 2026-07-28 | 2026-08-02 | −5.2% | ✗ | ✓ |
| 2026-08-04 | 2026-08-09 | −2.0% | ✗ | ✓ |
| 2026-08-11 | 2026-08-16 | **+7.8%** | ✗ | **✗** |
| 2026-08-18 | 2026-08-23 | −1.0% | ✓ | ✓ |
| 2026-08-25 | 2026-08-30 | −2.3% | ✗ | ✓ |

**1 of 5 inside the 50% interval and 4 of 5 inside the 90%.** A 50% interval should contain the truth about
half the time, so this is under-coverage — noisy at n = 5 (P(X ≤ 1 | n = 5, p = 0.5) = 0.19) but pointing one
way. The mechanism is visible in the error column: the misses are *level* misses, not noise misses, and the
prior rounds' predictive spread did not carry enough uncertainty about the anchor level and trend.

The response this week is therefore **not** an architecture change and **not** a blanket shrinkage factor:
the model is kept, the parameters are re-estimated, the median is placed at the shallow-decline end of the
evidence range rather than at its centre (§4.4), and the two parameters that carry *level* uncertainty are
**widened** — `I0` log-sd 0.11 → **0.14** and the shared reporting-regime noise 0.070 → **0.085**. On the
quantity that history actually scores — the at-risk increment — the resulting +1 predictive has a log-sd of
roughly **0.28–0.36**, i.e. in line with the observed 0.345, rather than the ~0.19 the raw noise model alone
would have produced.

---

## 4. DRC — evidence and arithmetic

### 4.1 What the feed actually did

```
   date        cum cases   cum deaths   daily step (cases / deaths)     source
   2026-08-15     4945        2325       +102 / +53                     mirror
   2026-08-16     5021         ---       + 76                           scraper
   2026-08-17     5105        2420       + 84 / +95 over 2 d            mirror
   2026-08-18     5208       (2476)      +103 / +56                     scraper (repaired)
   2026-08-19     5290        2516       + 82 / +40                     mirror
   2026-08-20     5375        2557       + 85 / +41                     mirror
   2026-08-21    (5458)      (2606)      + 83 / +49                     scraper (repaired)
   2026-08-22     5514        2642       + 56 / +36                     mirror  <- confirms last week's repair
   2026-08-23      ---       (2680)             / +38                   scraper (repaired)
   2026-08-24     5656        2715       +142 / +35   (2-day step)      mirror
   2026-08-25     5713        2755       + 57 / +40                     mirror
   2026-08-26     5794        2786       + 81 / +31                     mirror
   2026-08-27      ---       (2824)             / +38                   scraper (repaired)
   2026-08-28     5945        2862       +151 / +38   (2-day step)      mirror  <- ANCHOR
   2026-08-29      ---       (2911)             / +49                   scraper (repaired)
   2026-08-30    (6100)        ---       +155        (2-day step)       scraper (repaired)
```

### 4.2 Growth: interval-censored regression, plus block, weekly and pooled cross-checks

Gaps and unequal reporting intervals are handled by fitting `i(t) = exp(a + b·t)` directly to the **observed
increments**, each treated as a quasi-Poisson count whose mean is the exact integral of `i` over its own
interval (M11 — no interpolation, no gap-filling), de-spiked for 2026-07-22. Levels are reported at the
anchor; the fitting window runs to the **last observation** (2026-08-30 cases / 08-29 deaths), because those
two rows are legitimate evidence even though they are not the anchor.

| window | cases: level@anchor, r (se), ×/wk | deaths: level@anchor, r (se), ×/wk | pooled r (se), ×/wk |
|---|---|---|---|
| last 8 d | 77.00/d, **+0.0320** (0.0175), ×1.251 | 41.43/d, +0.0284 (0.0188), ×1.220 | — |
| last 10 d | 74.22/d, +0.0023 (0.0161), ×1.016 | 39.23/d, −0.0017 (0.0169), ×0.988 | — |
| last 12 d | 71.60/d, −0.0145 (0.0131), ×0.904 | 37.55/d, −0.0168 (0.0140), ×0.889 | **−0.0156** (0.0096), ×0.897 |
| last 14 d | 72.30/d, −0.0112 (0.0097), ×0.924 | 37.31/d, −0.0187 (0.0105), ×0.877 | **−0.0147** (0.0071), ×0.902 |
| last 16 d | 69.49/d, −0.0222 (0.0084), ×0.856 | 36.28/d, −0.0252 (0.0082), ×0.839 | **−0.0237** (0.0059), ×0.847 |
| last 18 d | 71.22/d, −0.0162 (0.0079), ×0.893 | 37.55/d, −0.0178 (0.0084), ×0.883 | **−0.0170** (0.0058), ×0.888 |
| last 21 d | 67.81/d, −0.0250 (0.0085), ×0.840 | 34.53/d, −0.0314 (0.0083), ×0.803 | **−0.0283** (0.0060), ×0.820 |
| last 28 d | 78.71/d, −0.0024 (0.0078), ×0.983 | 41.38/d, −0.0060 (0.0080), ×0.959 | straddles the 08-04→08-08 hole |
| last 35 d | 80.03/d, −0.0004 (0.0052), ×0.997 | 44.68/d, +0.0023 (0.0059), ×1.016 | straddles the hole and the 07-22 dump |

**This is a genuine change from last week.** A week ago the month-scale reads were all positive (+0.003 to
+0.012/d) and only the 10-day read was negative. Now **every window from 12 to 21 days is negative on both
metrics**, the only positive reads are the two shortest and noisiest (8 d and 10 d), and the ≥28-day windows
read ≈ 0 solely because they straddle the reporting hole. The identifiable statement this week is that
**r is negative and of order −0.015 to −0.025/day**, not merely that it has crossed zero.

**Cross-check 1 — matched clean blocks bounded by reported cumulative values.**

```
  cases,   6d blocks   2026-08-18 -> 08-24  74.67/d   2026-08-24 -> 08-30  74.00/d   ratio 0.991  (x0.990/wk)
  deaths,  6d blocks   2026-08-17 -> 08-23  43.33/d   2026-08-23 -> 08-29  38.50/d   ratio 0.888  (x0.871/wk)
  deaths,  7d blocks   2026-08-15 -> 08-22  45.29/d   2026-08-22 -> 08-29  38.43/d   ratio 0.849  (x0.849/wk)
  recovd,  6d blocks   2026-08-17 -> 08-23  20.67/d   2026-08-23 -> 08-29  25.17/d   ratio 1.218  (x1.258/wk)
  recovd,  7d blocks   2026-08-15 -> 08-22  22.86/d   2026-08-22 -> 08-29  23.71/d   ratio 1.038  (x1.038/wk)
```

This is the **most conservative** read available and it is why the median is not pushed harder down: on the
cleanest matched block the *cases* series is essentially **flat** (×0.99/week), while deaths fall ×0.85–0.87.
Recoveries are **rising**. Last week cases and deaths moved together (×0.910 / ×0.895); this week they do
not, and the divergence is exactly the falling incremental CFR discussed in §4.5.

**Cross-check 2 — weekly de-spiked totals, week ending Sunday.**

```
  wk end 07-12  339.0 cases / 198.0 deaths (CFR 0.584)      wk end 08-09  579.0 / 304.0   (0.525)  x1.072
  wk end 07-19  460.0 / 248.0 (0.539)  x1.357               wk end 08-16  640.0 / 361.5*  (0.565)  x1.105
  wk end 07-26  543.0 / 271.0 (0.499)  x1.180 (de-spiked)   wk end 08-23  564.0*/ 307.5   (0.545)  x0.881
  wk end 08-02  540.0 / 270.0 (0.500)  x0.994               wk end 08-30  515.0 / 269.5^  (0.523)  x0.913
     * = one interpolated endpoint;  ^ = deaths nowcast to 08-30 at the trailing 6-day rate
  last 2 weeks geometric mean:  cases x0.8970/wk (r = -0.01552/d)   deaths x0.8634/wk (r = -0.02098/d)
  last 3 weeks geometric mean:  cases x0.9617/wk (r = -0.00558/d)   deaths x0.9606/wk (r = -0.00574/d)
```

The peak week of the outbreak was the one ending **2026-08-16 (640 confirmed cases)**, and the two weeks since
have fallen ×0.881 then ×0.913. That is now **two consecutive declining weeks on both metrics**, which the
prior did not have.

**Cross-check 3 — leave-one-out on the 16-day cases fit.** Dropping each of the 14 increments in turn moves
r only within **[−0.0298, −0.0161]**; no single observation drives the negative sign. The single most
influential point is the **last** one: dropping 2026-08-28 → 08-30 (+155) makes the fit *more* negative
(−0.0298), i.e. the most recent two days are the strongest evidence **against** a steep decline.

**Cross-check 4 — the other reported flows, and the one that disagrees.**

| indicator | reading | direction |
|---|---|---|
| confirmed deaths | 45.29/d (08-15→08-22) → 38.43/d (08-22→08-29) | **decelerating, ×0.849/wk** |
| recoveries | 22.86/d → 23.71/d (7-day blocks); 20.67 → 25.17 (6-day) | **rising** — but recoveries lag confirmations by design |
| **suspected in isolation (stock)** | 570 (08-11) → 730 → 782 → 837 → 737 → 808 → 792 → 770 → 843 → **896 (08-28, series high)** | **rising through a series high — points the other way** |
| suspected under investigation (backlog) | 14,673 at 2026-08-05; **no reading in 23 days** | large, stale |

The isolation stock is the one live indicator contradicting the decline, and unlike last week it is no longer
a one-day spike: it has risen on 4 of the last 5 readings to a series high of 896. If that reflects a
confirmation-throughput bottleneck rather than a widening alert net, reported confirmations would rebound.
It is **not** in the centre of the forecast; it is a named reason the upper tail is kept wide (§8.3).

**Day-of-week screen.** Single-day case steps since 2026-07-30 average 74.7 (Mon), 94.0 (Tue), 87.3 (Wed),
73.5 (Thu), 89.3 (Fri), 77.3 (Sat), 100.7 (Sun) against an overall 86.2. The apparent Sunday excess (×1.17)
is produced by a single observation — the 2026-08-09 catch-up day (+172) — and with n = 2–4 per weekday
nothing here is estimable. **No day-of-week adjustment is applied**, which matters because all four horizons
are Sundays.

### 4.3 Anchor incidence level I₀ — and why no final-size model is fitted

Candidates for the daily reported confirmed-case rate at 2026-08-28 (all endpoint-bounded, all using reported
cumulative values only):

| estimate | value | comment |
|---|---|---|
| 2026-08-21 → 08-28 (7 d) | 69.57 | |
| interval-censored 16-day fit, level @ anchor | 69.49 | fits a steep negative r, so its level is pulled down |
| 2026-08-20 → 08-28 (8 d) | 71.25 | |
| 2026-08-22 → 08-28 (6 d) | 71.83 | |
| 2026-08-20 → 08-30 (10 d) | 72.50 | the window the prior's +1 was scored on |
| interval-censored 14-day fit | 72.30 | |
| 2026-08-22 → 08-30 (8 d) | 73.25 | |
| **median of all 29 short-window reads** | **73.64** | |
| **adopted I₀** | **74.00** | = the 6-day block 2026-08-24 → 08-30 |
| interval-censored 10-day fit | 74.22 | |
| 2026-08-26 → 08-28 (2 d) | 75.50 | |
| 2026-08-26 → 08-30 (4 d) | 76.50 | |
| 2026-08-25 → 08-30 (5 d) | 77.40 | |
| 2026-08-28 → 08-30 (2 d) | 77.50 | the two most recent days |

**I₀ = 74.0/day**, essentially the median of the short-window reads and the cleanest 6-day block. It is a
deliberate **−14.9% step down** from last week's adopted 87.0, matching the realised 72.5/day over the
prior's own +1 window. `I₀ ~ lognormal(log 74.0, 0.14)`, 90% interval **[58.8, 93.1]** — deliberately wider
than the 67.2–79.3 spread of the candidate table, because §3 shows that what has repeatedly gone wrong is the
*level*, not the noise around it.

*Why not a Richards / generalized-logistic final-size fit.* M12's practical-identifiability results rest on
series with a **complete ascending and plateau phase**. Here the peak week is two weeks old and the decline is
two data points long, so a fitted carrying capacity K would be an artifact of the parameterisation rather than
of the data. The damped-growth form below is deliberately **local**: it extrapolates a decaying growth rate
and has no carrying capacity to over-identify, and it makes no claim about the eventual size of the outbreak.

### 4.4 Model specification (DRC)

Damped-growth daily de-spiked incidence (M3/M13-motivated), Monte-Carlo ensemble (M4), 200,000 draws,
seed 20260901. Window totals are Simpson integrals of `I(t)` on a ≤0.25-day grid.

```
r(t) = r_inf + (r0 - r_inf) * exp(-t / tau)
I(t) = I0 * exp( r_inf*t + (r0 - r_inf)*tau*(1 - exp(-t/tau)) )
```

| parameter | draw | rationale |
|---|---|---|
| `I0` | lognormal(log **74.00**, **0.14**) cases/day | §4.3; 90% [58.8, 93.1]. Widened from the prior's 0.11 on the §3 coverage evidence |
| `r0` | N(**−0.014**, **0.016**) /d, ×0.907/wk | Placed at the **shallow-decline end** of the evidence: the pooled 12/14/18-day reads are −0.0156/−0.0147/−0.0170 and the weekly-totals read is −0.0155, while the pooled 16-day and 21-day reads (−0.0237, −0.0283) and the deaths blocks (−0.020 to −0.024) are steeper and are **not** extrapolated. sd from the spread across the ten case estimators (sd 0.0091) combined with their sampling se. 90% span **[−0.040, +0.012]/d = ×0.75–×1.09/wk**; **19% of draws have r0 > 0.** |
| `r_inf` | N(**−0.018**, **0.027**) /d, ×0.882/wk | Asymptotic growth. Motivated by the monotone deceleration of r across the record (+0.037 early July → +0.014 → ≈0 → now ≈ −0.017) and by deaths decelerating faster than cases. Widened from the prior's 0.021 to 0.027 because M5 says calibration degrades beyond 2 weeks and this is the parameter that dominates +3/+4. 90% span [−0.062, +0.026]/d; **25% of draws have r_inf > 0** (growth resumes). |
| `tau` | lognormal(log **14** d, 0.45) | 90% ≈ [6.7, 29.3] d, centred on M1's 15.3-day serial interval |
| conditioning head | **+155 cases** over 2026-08-29…08-30 and **+49 deaths** on 2026-08-29 held at their reported values; only the remaining 7 (cases) / 8 (deaths) days of the +1 window are simulated | §2. Removes 2 of 9 days of uncertainty from +1 and makes the floors automatic |
| reporting staleness `L` | 0/1/2/3 d w.p. **0.818/0.114/0.045/0.023**, persistent per draw | **Measured, not assumed**: for each of the last 44 covered calendar days, the age of the newest usable cases record. Mean 0.273 d. 7 of the 8 Sundays since 2026-07-19 carry a same-day cases record. Reported cumulative at a horizon reflects incidence to (horizon − L) |
| batch dump | per 7 days: Bernoulli(**0.11**) × lognormal(log 290, 0.60) cases, scaled to window length | empirical base rate 1 dump in 109 days (15.6 weeks) = 0.064/wk, uplifted ~1.7× because ~14,700 suspected cases were under investigation at the last reading and the isolation stock is at a series high; median size 290 ≈ the one observed excess (296). P(≥1 dump in 30 d) ≈ 0.40 |
| count noise | negative binomial, **empirically estimated daily dispersion**: cases **k = 10.0**, deaths **k = 12.0**; an *n*-day window uses k = n·k_daily | estimated on genuinely observed consecutive-day steps: cases var/mean 3.93 (14 d) / 9.23 (21 d) / 8.46 (28 d) ⇒ k_daily 28.8 / 11.0 / 11.6; deaths 1.65 / 4.95 / 4.25 ⇒ k_daily 66.6 / 12.0 / 14.3. The adopted values are **wider than every point estimate**, deliberately, per M4/M5 |
| regime noise | ×lognormal(0, **0.085**) | shared multiplicative reporting-regime noise applied to cases and deaths together so they stay correlated; raised from the prior's 0.070 both on the §3 coverage evidence and because **5 of the last 10 rows came from the scraper path** |
| CFR | §4.5 | deaths = NB(CFR·(lag-mixed case rate)·window) + CFR_batch·batch, cumulative deaths capped at cumulative cases |

### 4.5 Deaths and CFR

De-spiked incremental CFR over clean, endpoint-bounded windows ending at the anchor:

```
  08-22 -> 08-28  0.5104     08-19 -> 08-28  0.5282     08-20 -> 08-28  0.5351
  08-18 -> 08-28  0.5237     08-12 -> 08-28  0.5297     08-14 -> 08-28  0.5354
  08-21 -> 08-28  0.5257     08-16 -> 08-28  0.5298     08-10 -> 08-28  0.5354
  08-17 -> 08-28  0.5262     08-13 -> 08-28  0.5320     08-15 -> 08-28  0.5370
                             08-11 -> 08-28  0.5323
  mean of those 13 reads 0.5293,  median 0.5298,  range 0.5104-0.5370
  weekly, de-spiked:  07-26 0.499  08-02 0.500  08-09 0.525  08-16 0.565  08-23 0.545  08-30 0.523
  naive cumulative @ anchor:   2862/5945 = 0.4814  (0.4757 a week ago -- still rising ~0.005/wk)
  CFR among RESOLVED cases:    2862/(2862+1327) = 0.6832
```

* **Lag structure, re-estimated on 8 complete weeks:** corr(log weekly deaths, log weekly cases) is highest
  at **lag 0** (**0.9760**, vs 0.3537 at 1 week and −0.1100 at 2 weeks) — even more sharply lag-0 than last
  week. Pooled incremental CFR 0.5373 (lag 0), 0.5808 (lag 1), 0.6372 (lag 2). The resolved-case CFR of
  **0.6832** sits close to M1's known-outcome 70.8%, confirming deaths are ascertained ahead of recoveries in
  this ledger; per **M14**, the naive cumulative 0.4814 is the *downward-biased* quantity and is not used to
  drive the model.
* **Adopted:** deaths driven **contemporaneously** with reported cases plus a **one-week lag component** —
  the case rate feeding deaths in window *k* is `(1−w)·rate_k + w·rate_{k−1}` with `w ~ Beta(2, 8)`
  (mean 0.20); `rate_0` = the observed **72.78/day** over 2026-08-19 → 08-28, the 9 days matching window +1.
* CFR level per draw ~ **N(0.514, 0.043)**, weekly drift ~ N(0, 0.010), clipped to [0.32, 0.72]. The centre
  is **lowered** from last week's 0.532 so that after the lag uplift the *implied* incremental CFR lands at
  **0.526–0.530** — i.e. on the mean of the 13 endpoint reads (0.5293) rather than above it. (Last week's
  0.532 + lag implied 0.538–0.543 against a realised 0.510–0.537, which was the one part of the prior that
  ran high in the same direction as its level error.)
* **The drift is deliberately zero-centred, not negative.** The weekly incremental CFR has run
  0.499 → 0.500 → 0.525 → 0.565 → 0.545 → 0.523: the recent fall follows an equal-sized rise, so this reads
  as mean-reverting noise around ≈ 0.53, not a trend. Extrapolating a CFR decline would have been the easy
  way to reproduce this fortnight's cases-flat/deaths-falling divergence and is **not** done; instead deaths
  and cases share one growth path and the divergence is absorbed as noise.
* Batch-dump cases convert at CFR ~ N(**0.67**, 0.08) (observed within the 2026-07-22 step).
* **Sanity band.** Historical BDBV CFR 30–50% (M7), and 40% among the 43 acute-phase-confirmed cases of the
  2007 Uganda outbreak (M6). A *confirmed-only* ledger in which deaths are ascertained faster than recoveries
  must sit **above** the true infection CFR, so a reported incremental CFR near 0.53 against a naive
  cumulative CFR of 0.481 is what is expected.

### 4.6 Scale check on the central path

30-day increment from the anchor (5,945 / 2,862) under alternative extrapolations, with the probability the
forecast's +4 cumulative-case predictive assigns to reaching that level:

| assumption | cum 2026-09-27 | P(forecast ≥ this) |
|---|---|---|
| ×0.85/week sustained | 7,544 | 0.750 |
| ×0.90/week sustained | 7,731 | 0.606 |
| **posterior median reported (this forecast)** | **7,783** | **0.500** |
| ×0.95/week sustained | 7,938 | 0.451 |
| **flat forever at the adopted I₀ = 74.0/day** | 8,165 | **0.307** |
| flat at the last 2-day read (77.5/day) | 8,270 | 0.252 |
| ×1.05/week sustained | 8,414 | 0.189 |

The median corresponds to roughly **×0.91/week** — shallower than every one of the four independent two-week
reads of the turn (weekly totals ×0.897, deaths 6-day blocks ×0.871, deaths 7-day blocks ×0.849, pooled
16-day fit ×0.847) and much shallower than the pooled 21-day fit (×0.820). It still assigns **31%**
probability to a path at least as high as *flat forever* and **19%** to continued ×1.05/week growth. The bend
is **fitted, not imposed**, and the model remains far from committing to a decline.

Median 7-day-equivalent path and the implied daily rate:

```
+1 (9 d)  635 new  =  70.6/day   7-d equiv 494   (last observed week, ending 08-30: 515)
+2 (7 d)  444 new  =  63.4/day   x0.911 per week
+3 (7 d)  400 new  =  57.1/day   x0.901 per week
+4 (7 d)  359 new  =  51.3/day   x0.897 per week
```

Over the whole 30 days the reported outbreak grows **+30.9%** (5,945 → 7,783). Over the *preceding* 30 days
(2026-07-29 → 08-28, dump-free, cases at 07-29 interpolated as 3,523.3 between 07-27 = 3,360 and
07-30 = 3,605) it grew **+68.7%**. Most of that halving is arithmetic — the same absolute increment is a
smaller *proportional* rise on a larger base — but not all of it: the absolute increment also falls, from
**+2,422 observed to +1,838 forecast** (−24%).

---

## 5. Results

`forecasts/numbers/2026-09-01_full.csv`

### DRC (anchor 2026-08-28: 5,945 cases / 2,862 deaths)

| metric | type | +1 (09-06, 9 d) | +2 (09-13) | +3 (09-20) | +4 (09-27) |
|---|---|---|---|---|---|
| cases | new | **635** [556–738] (458–1022) | **444** [364–550] (275–839) | **400** [308–528] (211–824) | **359** [253–517] (154–875) |
| cases | cumulative | **6,580** [6501–6683] (6403–6967) | **7,024** [6873–7218] (6702–7610) | **7,424** [7190–7714] (6927–8248) | **7,783** [7458–8187] (7095–8938) |
| deaths | new | **337** [293–394] (239–586) | **234** [191–292] (144–491) | **211** [162–278] (112–459) | **190** [135–272] (83–480) |
| deaths | cumulative | **3,199** [3155–3256] (3101–3448) | **3,433** [3349–3544] (3255–3794) | **3,644** [3515–3809] (3372–4127) | **3,834** [3656–4059] (3459–4481) |

*(brackets = 50% interval, parentheses = 90% interval)*

Implied **cumulative** CFR on the median path: 0.4862 → 0.4888 → 0.4908 → **0.4926**. Implied **incremental**
CFR: 0.5307 → 0.5270 → 0.5275 → 0.5292. Both sit inside the data-supported band: thirteen direct endpoint
reads averaging 0.5293 (range 0.510–0.537), weekly 0.499–0.565, and a naive cumulative CFR of 0.4814 at the
anchor rising ~0.005/week. The CFR implied by the *corners* of the 90% boxes spans **0.387 – 0.632**, inside
the outer sanity band.

Interval widths, all non-decreasing with horizon:

```
cases  cumulative  50%   182 -> 345 -> 524 ->  729      90%   564 ->  908 -> 1321 -> 1843
deaths cumulative  50%   101 -> 195 -> 294 ->  403      90%   347 ->  539 ->  755 -> 1022
```

At +4 the 90% band is **+14.8%/−8.8%** of the median on cases and +16.9%/−9.8% on deaths, against last week's
+16.3%/−10.5% and +19%/−12%. In absolute terms the +4 band spans an average of **38.3 to 99.8 confirmed
cases/day** over the 30 days from the anchor, which as a sustained exponential from I₀ = 74.0/day is
**×0.704/week to ×1.143/week** (median ×0.913); the +1 band spans 50.9 to 113.6/day. The residual tightening
relative to last week
comes entirely from the structure of the data, not from a judgement call: **2 of the 9 days of the +1 window
are already reported and are conditioned on**, the feed produced a usable figure on every one of the last 23
days with no hole, and the 14-day dispersion estimates fell sharply (cases var/mean 8.46 → 3.93). It is
deliberately offset by the widened `I0`, `r_inf` and regime-noise terms (§3, §4.4).

The quantity that history actually scores is the **at-risk increment** — the part not already published. Net
of the 6,100 floor, +1 is **480 more confirmed cases [401–583] (303–867)**, i.e. −16%/+21% at 50% and
−37%/+81% at 90%. That is a log-sd of 0.28–0.36 against the 0.345 observed across the five prior rounds.

### Uganda (anchor 2026-07-28: 20 cases / 2 deaths)

| metric | type | +1 (09-06) | +2 (09-13) | +3 (09-20) | +4 (09-27) |
|---|---|---|---|---|---|
| cases | new | **0** [0–0] (0–2) | **0** [0–0] (0–2) | **0** [0–0] (0–2) | **0** [0–0] (0–2) |
| cases | cumulative | **20** [20–20] (20–22) | **20** [20–20] (20–23) | **20** [20–20] (20–23) | **20** [20–21] (20–23) |
| deaths | new | **0** [0–0] (0–1) | **0** [0–0] (0–1) | **0** [0–0] (0–1) | **0** [0–0] (0–1) |
| deaths | cumulative | **2** [2–2] (2–3) | **2** [2–2] (2–3) | **2** [2–2] (2–3) | **2** [2–2] (2–3) |

---

## 6. R sanity check

Converting the growth reads to R with M2's gamma-GI formula `R = (1 + r/b)^a` and M1's 15.3 ± 9.3 d serial
interval (a = 2.7066, b = 0.17690 d⁻¹):

| r (per day) | source | R |
|---|---|---|
| +0.0023 | 10-day interval-censored cases fit | 1.04 |
| −0.0015 | matched 6-day cases blocks | 0.98 |
| −0.0140 | **adopted r0** | **0.800** |
| −0.0147 | pooled 14-day fit | 0.791 |
| −0.0155 | weekly totals, last 2 weeks | 0.780 |
| −0.0180 | **adopted r_inf** | **0.748** |
| −0.0210 | weekly death totals, last 2 weeks | 0.710 |
| −0.0237 | pooled 16-day fit | 0.678 |
| −0.0283 | pooled 21-day fit | 0.624 |

The adopted central path corresponds to **R ≈ 0.80 falling toward ≈ 0.75** — clearly below the threshold,
consistent with a controlled EVD outbreak whose reported curve has peaked. Note that with a 15.3-day
generation interval, R = 0.80 is a **20% decline per generation**, so the flattening-then-falling seen in the
counts over four weeks is compatible with R only modestly below 1 — which is precisely why the intervals
still cover substantial upside. This is a *plausibility* check on the reported-count model, not an
independent transmission estimate.

---

## 7. Uganda — evidence and arithmetic

### 7.1 State at anchor (2026-07-28) — a frozen ledger, and this week a frozen dashboard too

* Cumulative confirmed **20**, deaths **2**, recoveries **18**, **current admissions 0**, **active contacts
  under follow-up 0**, 821/831 contacts completed 21-day follow-up, 604 alerts (594 verified),
  **3,525 persons tested**, 5,465 travellers screened.
* Last new confirmed case **2026-06-21** — 37 consecutive zero-case reporting days to the end of the series,
  **72 days** before `forecast_date`, **98 days** by +4.
* 42-day rule (M10): 2026-06-21 + 42 d = **2026-08-02**, now 30 days past. An end-of-outbreak declaration is
  overdue and would freeze the ledger at 20 / 2 by construction.
* Realised CFR **2/20 = 0.10**, far below M6's 40% among acute-phase-confirmed BDBV cases in 2007 — consistent
  with early detection and care in a small imported cluster.

**The one new piece of Uganda information this week is the *absence* of one.** Last week the snapshot's
`total_persons_tested` had been revised 2,482 → 3,525 at an unchanged as-of date, and the prior read that as
evidence of a live backend and raised its visibility factor from 0.70 to 0.74. This week **nothing changed**:
the case CSV is byte-identical for a fifth week, every snapshot field including `total_persons_tested` is
unchanged, `dashboard_as_of_date` is still 2026-07-28, and only `dashboard_updated_relative` rolled from
"Updated 28 days ago" to **"Updated 35 days ago"**. The live-backend evidence did not repeat, so:

* the per-window **visibility factor** — P(a real event becomes visible in this feed by the horizon) — is
  returned from 0.74 to **0.70**;
* the **control-erosion ladder** is lowered from 0.025/0.045/0.070/0.095 to **0.022/0.040/0.062/0.085**,
  reflecting 72 case-free days, 4,897 zero-event source cases of hardened-phase exposure, and a DRC epidemic
  that is now declining rather than plateauing.

**Median forecast: no change. 0 new cases and 0 new deaths at every horizon; cumulative stays 20 / 2.**
The entire question is the upside.

### 7.2 Importation hazard — the upper tail

Calibrated on the in-repo record, with DRC reported confirmed cases as the exposure metric:

| phase | window | DRC new confirmed | Uganda new confirmed | rate per source case |
|---|---|---|---|---|
| 1 — pre-hardening | 2026-05-14 → 06-21 | 1,040 | 20 | **0.01923** |
| 2 — hardened, PoE screening | 2026-06-21 → **08-28** | **4,897** | **0** | Jeffreys Gamma(0.5, 4897): mean **1.021e-4**, median 4.65e-5, **95th 3.92e-4** |

Phase-1's rate applied to phase-2 exposure would have predicted **94.2** importations; **0** occurred. Rule
of three (M9): 3/4,897 = **6.13e-4**, so the Jeffreys 95th (3.92e-4) is the *tighter* of the two — the tail
is not artificially inflated. Phase 2 gained 570 more zero-event source cases this week, so the posterior
mean fell from 1.156e-4 to 1.021e-4.

Model: `λ` = the Jeffreys phase-2 posterior ("controls hold") with an **absorbing control-erosion** scenario
(`λ ~ Gamma(2, mean 1.4e-3)`, ≈ 1/14 of the phase-1 rate) at the cumulative probabilities above. Exposure is
the **simulated DRC reported new cases**, correlated draw-by-draw with the DRC forecast; the +1 window
additionally contains the **2,503** DRC cases already reported 2026-07-28 → 08-28, which is why the +1 window
carries ~5× the exposure of any later window. Cluster size per event = index + NegBin secondaries, mean
**0.35** (Uganda's own 15 imported → 5 local = 0.333) with dispersion **k = 0.40** (M8, EVD k ≈ 0.37).
New-case CFR ~ Beta(2, 6) (mean 0.25, 90% ≈ 0.06–0.52), straddling Uganda's realised 0.10 and M6's 0.40.

Resulting posterior probabilities:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| P(any new reported confirmed case) | 0.185 | 0.209 | 0.233 | 0.256 |
| P(any new reported death) | 0.072 | 0.083 | 0.095 | 0.107 |
| P(cumulative cases ≥ 21) | 0.185 | 0.209 | 0.233 | **0.256** |
| P(cumulative cases ≥ 22) | **0.083** | 0.098 | 0.114 | 0.132 |
| P(cumulative cases ≥ 23) | 0.044 | **0.054** | **0.064** | **0.077** |
| P(cumulative cases ≥ 24) | 0.026 | 0.032 | 0.039 | 0.048 |
| P(cumulative deaths ≥ 3) | **0.072** | **0.083** | **0.095** | **0.107** |

Bold entries are the ones that set a bound. Cumulative cases `hi90` = 22 / 23 / 23 / 23 and cumulative deaths
`hi90` = 3 at every horizon are **genuine q95 values**; cumulative cases `hi50` = 21 at +4 is a **genuine q75**
(P(≥21) = 0.256 > 0.25).

*Revision from last week.* Lower at every horizon (last week 0.176/0.213/0.248/0.281 for any new case), and
the +4 cumulative `hi90` steps 24 → 23. The tightening is driven by 570 more zero-event source cases, a DRC
path that now generates ~440 rather than ~570 new cases per week of exposure, and the lowered erosion ladder.

---

## 8. Key assumptions, and where the data were too thin

1. **The turn is read, not imposed — and the median sits at the shallow end of what the data say.** Four
   independent two-week reads give ×0.897/wk (weekly totals — the conservative one), ×0.871 and ×0.849
   (matched clean death blocks), ×0.847 (pooled 16-day fit). The adopted median is **×0.91/wk**, shallower
   than all four, and 31% of the predictive mass sits above a permanently flat path. Placing the median
   *inside* rather than at the centre of the evidence range is the deliberate response to §3's error history.
2. **The largest single risk remains that a reporting artifact is being read as epidemiology.** The defence:
   the window in question (2026-08-14 → 08-30) has no hole and no dump, every day reports at least one
   metric, and **deaths fall faster than cases** (×0.849 vs ×0.990 on matched blocks) — which a
   confirmations-only slowdown would not produce. If it is nonetheless an artifact, every DRC number here is
   low, and the +4 `hi90` of **8,938** (≈ 100 confirmed cases/day sustained for a month) is what covers that.
3. **The isolation stock points the other way and is not in the centre.** Suspected cases in isolation rose
   on 4 of the last 5 readings to a **series high of 896 on 2026-08-28**. Unlike last week's single spike this
   is now a two-week trend. If it reflects a confirmation-throughput bottleneck rather than a widening alert
   net, confirmations would rebound. It is the named reason `r_inf` was widened rather than narrowed and the
   dump probability was kept at 0.11 rather than lowered despite 37 dump-free days.
4. **The anchor deliberately trails the newest data by two days, but the newest data are conditioned on.**
   2026-08-30 (6,100 cases) and 2026-08-29 (2,911 deaths) are repaired *scraper* rows the mirror has not
   confirmed, so they are not the anchor; but they are held fixed inside the +1 window and act as floors.
   That is a change from last week's floors-only treatment and it is what makes +1 narrow. **If 6,100 turns
   out not to be cumulative confirmed cases, the +1 row is wrong by construction, not just off-centre.** The
   justification is (a) 6,100 sits 0.04% from the mirror-extrapolated expectation of 6,097.7 while being
   >100% away from every other slot, and (b) the repair rule has now been confirmed out-of-sample by the
   mirror twice (2026-08-15 and 2026-08-22).
5. **The label repair is a repair, not an observation.** Ten of the 15 repairable scraper rows needed
   relabelling and four values were discarded outright (§1.2). It is safe here because every read used is
   endpoint-based and because bracketing mirror values pin the assignment — but it is direct evidence that the
   fallback path is error-prone, and **5 of the last 10 rows come from it**. The dropped `39` on 2026-08-30 is
   the clearest single illustration: a real number, published by INSP, that this document cannot interpret.
6. **Reported confirmations are throughput-limited, and that is part of the target.** ~14,700 suspected cases
   were under investigation at the last reading (2026-08-05, now **23 days stale**). Because the target is
   *reported* confirmed counts, that backlog is modelled as an upside (batch term), not netted out. The
   largest structural risk remains that a throughput or reconciliation change moves reported counts without
   any change in true incidence. Readers wanting true incidence must combine this with
   `forecasts/underreporting/`.
7. **The 2026-07-22 step is an artifact, not incidence.** Excess +296 cases / +199 deaths against local
   medians of 72.5 / 37.0. 37 dump-free days since. If it were real transmission, every DRC growth read here
   is biased low.
8. **The 2026-08-04 → 08-08 reporting hole still contaminates every long window.** It is why the 28-day and
   35-day interval-censored fits read ≈ 0 growth while every window from 12 to 21 days reads −0.015 to −0.031.
   Those long windows are reported in §4.2 and then discarded; a reader who prefers them would get a
   substantially flatter forecast.
9. **Deaths are modelled contemporaneously with cases plus a 20% one-week-lag component** (§4.5). This is
   data-driven (lag-0 correlation 0.976 vs 0.354 at one week; resolved-case CFR 0.683 ≈ M1's 70.8%) but
   unusual for EVD, whose onset→death delay is ~9 days, and M14 is explicit that ignoring the case→death
   delay biases CFR estimates. On a turning curve this matters: if the true lag is longer than modelled,
   deaths will overshoot the median at +1/+2 and undershoot at +4. The N(0.514, 0.043) CFR prior and the
   [0.32, 0.72] clip are what absorb that.
10. **The cases/deaths divergence of the last fortnight is treated as noise, not signal.** Cases are flat on
    matched 6-day blocks while deaths fall ×0.85/week; mechanically that is a falling incremental CFR
    (0.565 → 0.545 → 0.523). Because the weekly CFR series has bounced 0.499 → 0.565 → 0.523 with no trend,
    the CFR drift is left **zero-centred** and both series share one growth path. If the CFR fall is real,
    this forecast's deaths are too high at +3/+4 and its cases too low.
11. **Damping is imposed; the decline is not engineered to a floor.** `r_inf` is centred at −0.018/d
    (×0.882/week), so the median path bends gently but never truncates and never reaches zero within the
    horizon. There is no licensed BDBV vaccine (M7), so no ring-vaccination mechanism would justify a sharp
    cut-off — and, symmetrically, none that would justify assuming the decline breaks upward.
12. **No final-size or peak-timing claim is made.** Per M12 the carrying capacity and deceleration parameter
    of a Richards/GLM fit are not practically identifiable from a curve whose decline is two weekly points
    long, so no such model is fitted and this document says nothing about the eventual size of the outbreak.
13. **Calibration beyond +2 is not claimed to be good.** M5 found real-time EVD forecasts well calibrated only
    one or two (at best three) weeks ahead, and M4 found the *uncontrolled-outbreak-with-reporting-noise*
    scenario poorly predicted by every team in the challenge. The +3/+4 bands are widened accordingly
    (90% width on cumulative cases 564 → 908 → 1,321 → 1,843) but should be read as indicative rather than
    validated. The +1 row is the only one with a five-round track record (§3), and that record says the
    *narrow* intervals have been the problem, not the wide ones.
14. **National aggregate only.** The DRC file has no geographic breakdown, so a national decline can conceal
    one health zone burning out while another ignites. This limits interval calibration more than the median.
15. **Uganda's upper tail is the thinnest part of this forecast — this is the place where the data were too
    thin for a genuinely defensible interval.** It rests on a 72-day window of zeros whose last five weeks
    come from a case series that has not advanced at all, and this week the dashboard produced no backend
    change of any kind. The hazard is not identified from 0 events: the medians (20 / 2) are as well
    supported as any number here; the `hi90` values are structured judgement, soft in both directions. The
    0.70 visibility factor and the erosion ladder are judgements, not estimates, and moving visibility from
    0.74 to 0.70 on one week of no news is itself a judgement call that could as easily have gone the other
    way.
16. **Uganda's feed may simply have ended.** The 42-day clock expired 2026-08-02 and `dashboard_as_of_date`
    has not moved since 2026-07-28. After a declaration the reported figures freeze at 20 / 2 by
    construction, which reinforces the median but means the zeros carry no information about true risk.
17. **Suspected/probable cases and deaths are excluded throughout.** The DRC `suspected` columns behave as
    point-in-time daily counts rather than cumulatives, and `national_cumulative_suspected_deaths` has been
    missing since 2026-07-11. They are used only as inflow/capacity indicators, never added to the basis.
18. **No day-of-week correction is applied** even though all four horizons are Sundays; the apparent Sunday
    excess in single-day steps (×1.17) is produced by the single 2026-08-09 catch-up day and is not estimable
    from n = 3 (§4.2).

---

## 9. Self-check

Run by `scripts/numbers_forecast_selfcheck_2026-09-01.py`, which reads **only** the emitted CSV and
`data/processed/`. It does not import the generator or the diagnostics module, and it re-derives both anchors
by its own rules — "not one of the metadata's scraper-fallback dates", "both cumulative confirmed columns
populated at their stored labels", "confirmed deaths ≤ confirmed cases", "both columns non-decreasing against
the newest accepted row" — and both floors by an independent bracketing rule. It lands on **DRC 2026-08-28 →
5,945 / 2,862** and **Uganda 2026-07-28 → 20 / 2**, and re-derives the floors **6,100 (2026-08-30)** and
**2,911 (2026-08-29)**. **All checks pass:**

* header exactly `forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,median,lo50,hi50,lo90,hi90`
* **32 rows total, 16 per country**; `metric` ∈ {cases, deaths}; `type` ∈ {new, cumulative}; `horizon` ∈ {+1..+4}; exactly one row per combination
* all four `horizon_date`s are **Sundays** on/after `forecast_date`, and are the next four such Sundays (09-06, 09-13, 09-20, 09-27)
* `anchor_date` per country matches the independently re-derived anchor; `days_from_anchor = horizon_date − anchor_date` on every row
* `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` at every row; all values non-negative integers
* 50% and 90% interval widths **non-decreasing with horizon** for every country × metric × type
* `cumulative(+k) median = anchor + Σ new(+1..+k) medians` exactly for all four series; every cumulative bound ≥ anchor; every DRC cumulative `lo90` ≥ the already-published 6,100 / 2,911
* implied DRC cumulative CFR in [0.45, 0.53] (0.4862 → 0.4926) and incremental CFR in [0.44, 0.60] (0.527–0.531); the CFR implied by the *corners* of the 90% boxes stays in [0.30, 0.75] (0.387–0.632)
* cumulative deaths ≤ cumulative cases on the median path
* every `new` row has `hi90 ≥ 1` and every cumulative `hi90` is strictly above its anchor, so no zero median collapses the upside
* the DRC +1 median implies 68.6 new confirmed cases/day over 2026-08-30 → 09-06 against a trailing observed 72.8/day — inside the 0.3–1.3× plausibility gate
* every outbreak figure traces to `data/processed/`; every imported parameter carries a citation in §1.3

Post-processing applied, stated precisely so raw and reported numbers can be told apart:

* **Cumulative medians are forced onto the running sum of the weekly-new medians**, as the schema requires,
  and the other four quantiles are shifted by the same offset. The raw unconstrained Monte-Carlo cumulative
  medians are 6,580 / 7,047 / 7,479 / **7,869** (cases) and 3,199 / 3,448 / 3,680 / **3,892** (deaths), i.e.
  the forced values sit **0.0% / −0.33% / −0.74% / −1.09%** (cases) and 0.0% / −0.44% / −0.98% / −1.49%
  (deaths) below them. The gap is structural, not noise: with P(≥1 dump in 30 days) ≈ 0.40, the median of the
  four-window *sum* exceeds the sum of the four window *medians*. Readers wanting the unconstrained cumulative
  predictive should add ~1–1.5% at +3/+4.
* **Upper bounds raised by the width-monotonicity rule.** The DRC +1 window is 9 days but only 7 of them are
  simulated, and the +2 window is a fully simulated 7 days, so the raw +2 widths are close to the +1 widths
  and three cells needed lifting: DRC cases `new` +2 `hi90` 808 → **839**; DRC deaths `new` +2 `hi50`
  290 → **292** and `hi90` 456 → **491**; DRC deaths `new` +3 `hi90` 458 → **459**. Every DRC cumulative row
  and every DRC +1, +3(cases), +4 row is **unforced**.
* **Uganda**, distinguishing model output from post-processing: `new` cases `hi90` = 2 is a **genuine q95 at
  +1** (P(≥2 in the window) = 0.083) and is carried to +2/+3/+4 by the anti-collapse floor plus the
  width-monotonicity rule (raw q95 there is 0 / 0 / 1, since P(≥1) = 0.045 / 0.049 / 0.051). `new` deaths `hi90` = 1 is a **genuine q95 at +1**
  (P(≥1) = 0.072) and the anti-collapse floor at +2…+4. Cumulative cases `hi90` = 22/23/23/23, cumulative
  deaths `hi90` = 3 at every horizon, and cumulative cases `hi50` = 21 at +4 are all **genuine quantiles**
  (§7.2).
