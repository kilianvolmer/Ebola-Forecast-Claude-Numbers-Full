# Turning-point / regime-change forecast — 2026 Bundibugyo EVD outbreak

**forecast_date:** 2026-07-28 (Tuesday)
**Output:** `forecasts/turning_points/2026-07-28_full.csv` (80 rows = 2 countries x 2 metrics x 5 events x 4 horizons)
**Scripts:**
- `scripts/turning_point_analysis_2026-07-28.py` — growth rates, Rt, change-point search, artifact sensitivity
- `scripts/turning_point_confounders_2026-07-28.py` — leading-indicator / confounder diagnostics
- `scripts/write_turning_point_forecast_2026-07-28.py` — CSV emission + coherence self-checks

This is the **first run** — there is no prior `reasoning/*_turning-point-forecast-full.md` in the repository to use as a prior (`git ls-files` shows only `.claude/`, `.github/` and `data/processed/`).

This forecast estimates **P(the shape of the curve changes)** — a regime classification. It is *not* a forecast of case or death counts, of spillover, or of under-ascertainment.

---

## 1. Sources

### Outbreak figures — repository only (no web figures used)

| Item | File | Provenance |
|---|---|---|
| DRC daily cumulative confirmed cases / deaths / recovered / suspected / isolation / investigation | `data/processed/DRC_numerical_data_daily.csv` (67 report days, 2026-05-14 → 2026-07-25) | INSP RDC national sitreps, mirrored via `INRB-UMIE/BDBV2026-Data` — see `data/processed/DRC_numerical_data_daily_metadata.json` (raw_base_url `https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/`; anchor sitrep N°72, `https://insp.cd/sitrep-n072-mvb_25-07-2026/`, 2026-07-25) |
| Uganda daily confirmed-case series | `data/processed/uganda/numerical_data_uganda_cases.csv` (59 rows, 2026-05-15 → 2026-07-21) | Uganda MoH dashboard |
| Uganda snapshot (deaths, contacts, admissions, imported/local split, screening) | `data/processed/uganda/numerical_data_uganda_numerical_values.csv` (2026-07-21) | Uganda MoH dashboard; `numerical_data_uganda_metadata.json` gives `dashboard_as_of_date = 2026-07-21`, "Updated 7 days ago" |
| Superseded INSP reports (used to confirm the sitrep revision behaviour) | `data/processed/outdated_INSP_reports.csv` | — |

Both series are national-authority sources (INSP RDC; Uganda MoH), so no WHO-vs-aggregator reconciliation was required. The two countries are kept on their **own** anchor dates rather than being forced onto a common date — they are different reporting systems (INSP daily sitrep vs MoH dashboard) and must not be mixed.

### Methods / parameters — from the literature (web), with citations

| Parameter / method | Value used | Source |
|---|---|---|
| EVD serial interval ≈ generation interval, gamma | mean 15.3 d, SD 9.3 d → shape a = 2.707, rate b = 0.1769 /d | WHO Ebola Response Team, *Ebola Virus Disease in West Africa — The First 9 Months*, NEJM 2014. https://www.nejm.org/doi/full/10.1056/NEJMoa1411100 (accessed 2026-07-28) |
| R from growth rate r, gamma GI: R = (1 + r/b)^a | applied to every r below | Wallinga & Lipsitch, *How generation intervals shape the relationship between growth rates and reproductive numbers*, Proc R Soc B 274:599–604 (2007). https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754 |
| Instantaneous Rt, renewal equation, Gamma(1,5) prior, 14-day sliding window | reported as "Cori Rt" | Cori et al., AJE 2013, as implemented in EpiEstim. https://mrc-ide.github.io/EpiEstim/articles/full_EpiEstim_vignette.html |
| Single change-point by binary segmentation on log(trailing-7-day incidence) | exhaustive split, min segment 7 d, RSS criterion | standard binary segmentation |
| WHO end-of-outbreak rule: 42 d (2 x 21-d max incubation) after the last case | applied to Uganda | WHO/AJE quantitative framework, https://academic.oup.com/aje/article/190/4/642/5922782 |
| Rt in EVD can fall fast once response matures | qualitative prior | *Rapid drop in the reproduction number during the Ebola outbreak in the DRC*, https://pmc.ncbi.nlm.nih.gov/articles/PMC4655090/ |
| BDBV historical outbreaks are small/short: Uganda 2007–08 = 149 cases, CFR ~36%; DRC Isiro 2012 = 38 confirmed / 13 confirmed deaths | structural prior only | https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3532309/ ; https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4479598/ |
| Ervebo/rVSV-ZEBOV is Zaire-ebolavirus-specific; cross-protection against Bundibugyo virus is unproven in humans (cross-reactive antibodies seen; NHP protection partial) | structural prior only | https://www.nejm.org/doi/full/10.1056/NEJMc2608018 ; https://cepi.net/bundibugyo-virus-what-it-and-what-it-not ; https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3868506/ |

No current-outbreak *figures* were taken from the web. Search results did surface headline counts for this outbreak; they were deliberately not used — every number below traces to `data/processed/`.

---

## 2. Framing

- **Affected countries (included): DRC, Uganda.**
- **DRC** — active, rapidly growing transmission. Included.
- **Uganda** — included as a *contained-but-not-closed* chain. It is **not** an excluded "single imported/recovered case": the MoH snapshot shows 20 cumulative confirmed with **15 imported and 5 local** cases plus 2 deaths, i.e. genuine onward domestic transmission. The chain is currently quiescent (last new confirmed case 2026-06-21; 0 current admissions; 0 active contacts under follow-up; 821 of 831 listed contacts have completed 21-day follow-up) but the outbreak has not been declared over — 2026-06-21 + 42 d = **2026-08-02**, i.e. the earliest possible end-of-outbreak declaration falls exactly on horizon +1.
- **Excluded:** none. No other country appears in `data/processed/`.
- **Anchors:** DRC 2026-07-25 (3,200 cumulative confirmed cases; 1,405 confirmed deaths). Uganda 2026-07-21 (20 cumulative confirmed cases; 2 cumulative deaths).
- **Horizons** — the newest dates in `data/processed/` are daily (DRC) / daily-dashboard (Uganda), so the weekly reporting week-ending was set to **Sunday** (verified: 2026-07-19 and 2026-07-26 are Sundays; 2026-07-28 is a Tuesday). The next four Sunday week-endings on/after `forecast_date`:

| horizon | horizon_date | days_from_anchor (DRC, 07-25) | days_from_anchor (Uganda, 07-21) |
|---|---|---|---|
| +1 | 2026-08-02 | 8 | 12 |
| +2 | 2026-08-09 | 15 | 19 |
| +3 | 2026-08-16 | 22 | 26 |
| +4 | 2026-08-23 | 29 | 33 |

Each horizon is a **point-in-time snapshot**: the regime at `horizon_date` compared against the anchor trajectory. A transient change that reverts nets to `plateau`; monotonicity across +1→+4 is not imposed.

---

## 3. DRC — evidence and arithmetic

### 3.1 The 2026-07-22 bulk reclassification (dominant confounder)

Day-on-day increments around the anchor (from `DRC_numerical_data_daily.csv`):

```
2026-07-18  +77 cases  +37 deaths
2026-07-19  +79        +37
2026-07-20  +50        +32
2026-07-21  +63        +34
2026-07-22 +369       +236   <-- anomaly
2026-07-23  +68        +40
2026-07-24 +102        +45
2026-07-25 +125        +51
```

- Incremental CFR within the 07-22 step = 236/369 = **64%**, far above the outbreak's naive confirmed CFR (1,405/3,200 = **43.9%**).
- Mean of the six preceding and three following report days: 76.3 cases/day, 37.8 deaths/day → **excess ≈ 293 cases and ≈ 198 deaths** in a single day.
- On 07-22 the ratio (new confirmed / same-day suspected count) = 369/318 = **1.16**, i.e. more confirmations than same-day suspects — arithmetically impossible without retrospective confirmation of previously banked suspects/community deaths.

**Verdict: reporting artifact (batch retrospective confirmation / death backfill), not a transmission event.** All headline growth figures below are given both raw and **de-spiked** (07-22 excess removed and the cumulative rebased); the de-spiked read is what drives the probabilities.

There is a mechanical corollary that matters for horizon +1: the 07-22 spike drops out of the trailing-7-day window on **2026-07-29**, which will make the *reported* 7-day case total fall by ~290 and the death total by ~200 in the days just before horizon +1. **An apparent peak-and-decline in the reported curve at or just before 2026-08-02 is very likely to be this artifact unwinding, not a true turn.**

### 3.2 Cases

Weekly (non-overlapping, week-ending Sunday) new confirmed, raw | de-spiked, with de-spiked week-over-week ratio:

```
wk end 2026-05-31   216 |  216   x2.35
wk end 2026-06-07   229 |  229   x1.06
wk end 2026-06-14   258 |  258   x1.13
wk end 2026-06-21   240 |  240   x0.93
wk end 2026-06-28   256 |  256   x1.06
wk end 2026-07-05   320 |  320   x1.25
wk end 2026-07-12   339 |  339   x1.06
wk end 2026-07-19   460 |  460   x1.36
partial 07-20..07-25 (6 d, 7-d equiv)  906 |  565   x1.23
```

- **June plateau regime** (wks ending 06-07 … 06-28): geometric mean **x1.037 / week**, r = **+0.0052 /d**, doubling time 133 d, **R_WL = 1.08** — an essentially flat epidemic for four weeks.
- **Current regime** (last 4 de-spiked weeks 320 → 339 → 460 → 565): geometric mean **x1.208 / week**, r = **+0.0270 /d**, **doubling time 25.7 d**, **R_WL = 1.47**. De-spiked Cori Rt (14-d window) at the anchor = **1.52**.
- Raw (spike-contaminated) figures for contrast: trailing-7 = 856 at anchor (de-spiked 563); raw r(14 d) = +0.0851/d, R_WL 2.90, Cori Rt 1.95. These overstate the truth.
- **Change-point:** binary segmentation on log(trailing-7-day cases) puts a single break at **2026-07-13**, slope **+0.0150/d → +0.0937/d** (38% RSS reduction). Even after de-spiking, the qualitative finding survives: the outbreak left its June plateau in the second week of July.

**Read: accelerating**, from a genuine plateau to renewed exponential growth at roughly x1.2/week (R ≈ 1.5). The acceleration is real but only ~2 weeks old, and its magnitude in the raw feed is roughly double the truth.

### 3.3 Deaths

```
wk end 2026-06-07    53 |   53   x1.39
wk end 2026-06-14    91 |   91   x1.72
wk end 2026-06-21    75 |   75   x0.82
wk end 2026-06-28   112 |  112   x1.50
wk end 2026-07-05   142 |  142   x1.26
wk end 2026-07-12   198 |  198   x1.40
wk end 2026-07-19   248 |  248   x1.25
partial 07-20..07-25 (7-d equiv)  511 |  280   x1.13
```

- **June "plateau" weeks for deaths: x1.285/week** (r +0.0358/d, R_WL 1.65) — deaths did **not** plateau when cases did.
- **Current 4 weeks: x1.255/week**, r = **+0.0325 /d**, doubling 21.3 d, **R_WL = 1.58**; de-spiked Cori Rt = **1.56**.
- Over the full 8 weeks deaths grew at x1.28/week vs cases x1.13/week → **the confirmed-case CFR has been rising**, consistent with an increasing share of confirmations arriving via post-mortem/community-death swabbing.

**Read: steady growth, mildly decelerating.** Unlike cases, deaths have sat in one broad regime (~x1.25–1.28/week) for eight weeks — a *more persistent* regime, which raises `continued_trend` for deaths relative to cases. The de-spiked last-week ratio of 1.13 is the first hint of softening but is one noisy point.

### 3.4 Confounders and leading indicators

| Indicator (anchor file) | Reading | Direction |
|---|---|---|
| **07-22 batch** (+369/+236, 64% incremental CFR) | artifact; inflates raw growth ~2x; will unwind out of the trailing window on 07-29 | manufactures a false peak/plateau at +1 |
| **Suspected-case inflow** (column is mislabelled "cumulative" — 28/65 consecutive pairs decrease, so it is a daily/point-in-time count). July mean 274/day, log slope **+0.0200/d (x1.15/week)**; June mean 182/day | independent inflow *is* growing, but at x1.15/wk vs confirmed x1.21/wk | corroborates real growth; caps how fast it can be |
| **Suspected cases in isolation** (occupancy): 680–780 since 2026-07-06, mean 743, log slope **+0.0007/d (x1.00/week)** | a prevalence measure that is dead flat for ~3 weeks while confirmed incidence rose ~50% | either genuine plateau in true incidence **or** isolation-bed capacity saturation (which would suppress ascertainment and *hide* a surge) — two-sided |
| **Suspected cases under investigation** (pending pipeline): 8,382 (07-13) → **12,010** (07-25), **+43% in 12 d = +3.0%/day** | a large and expanding backlog | mechanical upward pressure on confirmations for 1–2 weeks; raises the risk of further 07-22-style batch dumps |
| **Outcome ascertainment**: recovered 306 (07-10) → 571 (07-25) ≈ 17.7/day vs deaths 48.9/day; 1,976/3,200 (62%) of confirmed have a recorded outcome; CFR among *resolved* = **71.1%** | recoveries are being registered far more slowly than deaths | deaths are ascertained faster than recoveries; weakens the usual case→death lag and makes death backfill a live risk |
| **Right truncation** | anchor 2026-07-25 is 3 days before `forecast_date`; INSP sitreps are revised (`outdated_INSP_reports.csv` documents four supersessions) | the last 2–3 anchor days will likely be revised **up** |
| **Missing report days** 2026-06-12, 06-26, 06-28, 07-16 (and 05-15/16) | increments were spread evenly across the gap span | adds noise to daily reads; weekly aggregation mitigates |

### 3.5 Balance of forces, DRC

**Toward continued growth / re-acceleration**
- R ≈ 1.5 (both Wallinga–Lipsitch and Cori, de-spiked, cases and deaths agree) — comfortably above 1.
- The current growth regime is only ~2 weeks old (change-point 2026-07-13); regimes in this outbreak have persisted 3–5 weeks. Horizons +1 and +2 sit within ~1 generation interval (15.3 d) of the anchor, where persistence is strongest.
- A 12,010-strong investigation backlog growing 3%/day guarantees confirmation throughput pressure for at least the next 1–2 weeks.
- **No licensed Bundibugyo vaccine or therapeutic.** Ervebo/rVSV-ZEBOV is Zaire-specific; human cross-protection against BDBV is unproven. The ring-vaccination lever that truncated the recent DRC *Zaire* outbreaks is absent or unvalidated here, so the classic sharp engineered peak is less available.
- Isolation-bed saturation (flat occupancy at ~740–780) suggests the response is capacity-constrained, which historically precedes community transmission rather than control.

**Toward plateau / peak**
- This outbreak has already demonstrated a 4-week plateau at R ≈ 1.08 (June) — a direct base rate for a plateau regime recurring.
- The independent inflow indicator (suspects/day, x1.15/wk) and the flat isolation occupancy both grow slower than confirmed cases — some of the July acceleration is ascertainment catching up, and ascertainment catch-up is self-limiting.
- The surveillance machine is scaling hard (investigations 8.4k → 12.0k in 12 days; ~594 of 604 alerts verified in Uganda's mirror system), and EVD Rt has historically dropped fast once a response matures (Boende 2014).
- Once the 07-22 backlog is cleared, the reported curve mechanically falls back.
- BDBV's two prior outbreaks were small and short-lived; whatever the current scale, the intrinsic transmissibility of this species is not known to sustain West-Africa-scale growth indefinitely.

**Net:** `continued_trend` is the single most likely regime at +1, but it loses its majority from +2 onward as two generation intervals of response effort and artifact unwinding accumulate. `plateau` is the most likely *change*, being both the historically demonstrated alternative regime for this outbreak and the natural landing point for artifact reversion. `peak_decline` is very unlikely at +1 (nothing in the transmission data supports a true peak 8 days out) and grows toward +4. `reacceleration` stays a solid ~0.14–0.18 throughout: the change-point is fresh, the backlog is large, and there is no vaccine brake.

Deaths get uniformly **lower** change probabilities than cases at the same horizon, per the lag constraint: a case turn now would not be visible in deaths for 1–3 weeks, and deaths have the longer-running, more persistent regime. The caveat (recorded in the CSV's interpretation, not in its numbers) is that with 71% CFR among resolved cases and death-swab-driven detection, the effective case→death lag here may be shorter than the textbook 1–3 weeks; the constraint is nevertheless honoured as a coherence requirement.

**DRC probabilities**

| metric | horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|---|
| cases | +1 | 0.55 | 0.22 | 0.05 | 0.18 | **0.45** |
| cases | +2 | 0.44 | 0.27 | 0.11 | 0.18 | **0.56** |
| cases | +3 | 0.37 | 0.30 | 0.17 | 0.16 | **0.63** |
| cases | +4 | 0.33 | 0.31 | 0.22 | 0.14 | **0.67** |
| deaths | +1 | 0.65 | 0.18 | 0.03 | 0.14 | **0.35** |
| deaths | +2 | 0.55 | 0.24 | 0.06 | 0.15 | **0.45** |
| deaths | +3 | 0.45 | 0.28 | 0.12 | 0.15 | **0.55** |
| deaths | +4 | 0.38 | 0.30 | 0.19 | 0.13 | **0.62** |

---

## 4. Uganda — evidence and arithmetic

### 4.1 State at anchor (2026-07-21)

From `numerical_data_uganda_cases.csv` and `numerical_data_uganda_numerical_values.csv`:

- Cumulative confirmed **20**; cumulative deaths **2**; recoveries **18**; **current admissions 0**.
- Case days with >0 new confirmed: 05-15 (1), 05-24 (3), 05-25 (2), 05-26 (1), 05-29 (2), 06-02 (6), 06-04 (1), 06-05 (3), **06-21 (1)**. Nothing since.
- Weekly new confirmed (week-ending Sunday): 1, 3, 5, 10, 0, 1, 0, 0, 0, 0, 0 — **five consecutive zero weeks** (wk ending 06-28 through 07-26).
- **30 days of zero reported incidence** to the anchor; **37 days** to `forecast_date`. This exceeds the 21-day maximum incubation period (2026-06-21 + 21 d = 2026-07-12, already passed).
- **Active contacts under follow-up: 0**; contacts listed all-time 831, of which **821 completed 21-day follow-up**.
- Split: **15 imported / 5 local** — importation from DRC is the dominant mechanism, not sustained domestic transmission.
- Surveillance still running: 604 alerts, 594 verified, 2,482 persons tested, 5,465 travellers screened (2,105 inbound / 1,714 outbound).
- End-of-outbreak arithmetic: 2026-06-21 + 42 d = **2026-08-02** = horizon +1.

**Read: quiescent / effectively at zero, awaiting closure.** For a chain in this state the salient regime change is `reacceleration` (renewed sustained transmission), not plateau or peak.

### 4.2 Balance of forces, Uganda

**Toward reacceleration**
- The DRC epidemic across the border is at its largest ever and *accelerating* (§3.2) — importation pressure is at its outbreak maximum, and 15 of Uganda's 20 cases were imported.
- Substantial ongoing cross-border movement (5,465 travellers screened at the anchor).
- 18 survivors: EVD persistence in immune-privileged sites has repeatedly seeded flare-ups months after apparent control in DRC and Guinea.
- No licensed BDBV vaccine to protect responders or rings.

**Toward continued quiescence**
- 37 days > 21-day maximum incubation with zero cases; any undetected chain would very likely have surfaced.
- Zero active contacts, 821/831 follow-ups completed, zero current admissions — no known live chain.
- Active alert-based surveillance and testing continue at scale, so the zeros are informative rather than a reporting vacuum.

**Net:** `continued_trend` (stay at zero, likely formal closure around 2026-08-02) dominates. Reacceleration probability rises slowly with horizon as cumulative importation hazard accrues, but each horizon is an endpoint snapshot, so an isolated imported case that is detected and contained within the window nets to `plateau` (a low non-zero level) rather than `reacceleration`. `peak_decline` is near-degenerate at zero incidence and carries only the small mass for a blip that rises and is knocked back down inside the window. Nothing is set to 0.00 — the DRC epidemic next door is large and growing, and Uganda has already imported 15 cases from it.

Uganda deaths are held below Uganda cases at every horizon: a death regime change requires a case first, and with 0 current admissions the death series can only move after new infections are detected.

**Uganda probabilities**

| metric | horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|---|
| cases | +1 | 0.91 | 0.04 | 0.01 | 0.04 | **0.09** |
| cases | +2 | 0.87 | 0.05 | 0.02 | 0.06 | **0.13** |
| cases | +3 | 0.85 | 0.05 | 0.03 | 0.07 | **0.15** |
| cases | +4 | 0.83 | 0.06 | 0.03 | 0.08 | **0.17** |
| deaths | +1 | 0.95 | 0.02 | 0.01 | 0.02 | **0.05** |
| deaths | +2 | 0.93 | 0.03 | 0.01 | 0.03 | **0.07** |
| deaths | +3 | 0.91 | 0.03 | 0.02 | 0.04 | **0.09** |
| deaths | +4 | 0.89 | 0.04 | 0.02 | 0.05 | **0.11** |

---

## 5. Leading indicators to watch

1. **Does the trailing-7 fall by ~290 cases / ~200 deaths around 2026-07-29?** If yes, that is the 07-22 batch leaving the window — an artifact, not a peak. If the reported curve *does not* fall, the underlying growth is stronger than the de-spiked read.
2. **Suspected cases under investigation (12,010 at anchor).** A plateau or decline in this backlog while confirmations keep rising means the pipeline is being cleared → expect a subsequent drop in confirmations independent of transmission. Continued 3%/day growth means more batch dumps are coming.
3. **Suspected-case inflow (~274/day) and isolation occupancy (~743).** These are the cleanest transmission proxies available in this file. If occupancy breaks above ~800 the flatness was capacity saturation (bad); if inflow turns down for two consecutive weeks that is the earliest true-plateau signal.
4. **Recoveries vs deaths.** Recoveries at 17.7/day against deaths at 48.9/day is unsustainable if the true CFR is BDBV-typical (~34–36%); convergence would indicate outcome-reporting catch-up and would mechanically decelerate the death curve without any transmission change.
5. **Uganda:** any single new confirmed case, any non-zero "active contacts under follow-up", or slippage of the 2026-08-02 declaration date.
6. **Sitrep revisions.** `outdated_INSP_reports.csv` shows INSP republishes sitreps; anchor values for 07-24/07-25 may move.

## 6. Key uncertainties

- **Artifact vs. transmission is the central uncertainty for DRC.** The raw feed says R ≈ 1.95–2.90; the de-spiked feed says R ≈ 1.5; the independent inflow indicator says ~x1.15/week (R ≈ 1.3). The probabilities above are anchored on the de-spiked middle read, and the wide `plateau` mass reflects the possibility that even that overstates the truth.
- **Isolation-occupancy flatness is genuinely two-sided** — a true plateau or a saturated, ascertainment-limiting response. These imply opposite futures and cannot be distinguished from this file alone.
- **Case→death lag may be shorter than assumed** because confirmations appear to be substantially death-driven (CFR among resolved 71%). The mandated "deaths change ≤ cases change" ordering is applied as a coherence constraint; if detection is truly post-mortem-dominated, the death series could turn *simultaneously with*, not after, cases.
- **Denominator/geography are invisible here.** The file is national-aggregate only; a national plateau can conceal one health zone peaking while another ignites, and the change-point analysis cannot see that.
- **Uganda's zeros could in principle be a surveillance artifact**, but 2,482 tests, 594 verified alerts and 821 completed contact follow-ups argue strongly that they are real.
- Two-decimal rounding is applied after the coherence constraints, so all identities hold exactly at the ±0.01 tolerance.

## 7. Self-check (run by `scripts/write_turning_point_forecast_2026-07-28.py`)

- `continued_trend + any_substantial_change = 1` at every (country, metric, horizon) — PASS
- `any_substantial_change = plateau + peak_decline + reacceleration` (±0.01) — PASS
- all probabilities in [0,1] and strictly interior (no 0.00 / 1.00) — PASS
- deaths `any_substantial_change` ≤ cases `any_substantial_change` at every horizon, per country — PASS
- 40 rows per country, 80 total; header matches the required schema — PASS
- no monotonicity imposed across horizons (it happens to be monotone here because the underlying hazards accumulate, not because it was forced)
