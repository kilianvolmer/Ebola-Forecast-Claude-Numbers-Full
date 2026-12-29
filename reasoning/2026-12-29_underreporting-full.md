# Underreporting (ascertainment) nowcast — 2026 Bundibugyo Ebola outbreak, DR Congo

**forecast_date 2026-12-29 · information cutoff 2026-12-29T01:16Z · country DRC · anchor_date 2026-12-25**

**Output:** `forecasts/underreporting/2026-12-29_full.csv` — 6 rows (2 metrics × 3 quantities), no
horizon columns. This is a **present-state nowcast** of the share of true cases/deaths that is
**never** reported as confirmed. It is *not* a four-week forecast of counts, and it is *not* the
reporting-delay (late-reporting) task: cases and deaths still in transit through the funnel are
explicitly **removed** before any ascertainment inference (§4.1).

| metric | reporting_rate (median, 90%) | underreporting_rate | underreporting_factor |
|---|---|---|---|
| **cases** | **0.550** (0.410 – 0.710) | 0.450 (0.290 – 0.590) | **1.82×** (1.41 – 2.44) |
| **deaths** | **0.720** (0.540 – 0.861) | 0.280 (0.139 – 0.460) | **1.39×** (1.16 – 1.85) |

**Headline of this run: both of last week's adverse signals were retracted by their own source, so
both of last week's moves are (partly) reversed, and both metrics move up.**

1. **The death-side collapse was a database artefact.** WHO AFRO Weekly External Situation Report
   31 (data as of 2026-12-13) states that safe-and-dignified-burial completion in week 50 was
   1448/1551 (93.4%), "compared with 1064 of 1128 (94.3%) on the six days with data in week 49
   (**the national database was revised after the previous report, which gave 84.5% for week 49**)".
   Last run cut `q` from 0.790 to 0.775 on that 84.5%. It is restored to **0.787**.
2. **The case-detection discriminator reverted.** Community deaths were 150 of the 437 confirmed
   cases reported in week 50 — **34.3%** (ledger cross-check 150/438 = 34.2%) — back inside the
   33–35% band of weeks 47–48, after the 41% that WHO had called "a deterioration of case
   detection". The case shock is narrowed 0.174 → **0.169**.
3. **The cascade improved on its named weak point**: 1826 of 3061 investigated suspected cases
   (**59.7%**) were isolated and transferred within 24 h, against a *restated* 48.6% in week 49.
   Contact follow-up recovered (ECDC 74.4% → **78.6%**; AFRO weekly 80.6% → 81.5%) and — unlike
   last week's "improvement" — **not** because a denominator was cut: the national pool grew from
   31 078 to 32 169 and Nord-Kivu's workload from 18 728 to 21 415 while its performance rose
   74.7% → 77.6%.
4. **The community share of confirmed deaths fell** to 60.0% (150/250) from 64.2%, the lowest since
   week 46, so `s` falls and confirmed/known rises.
5. **X1 published a twelfth vintage** (cut-off 2026-12-18, built 2026-12-22): its multiplier fell
   2.1281× → **2.0547×** and its own interval narrowed.
6. **Against all of that**: p_obs rose 0.5100 → **0.5132**; AFRO31's DHIS2 line list *by onset* runs
   **16–21% below** the ledger's report-date increments in settled weeks; the anchor sits **two days
   behind the series end** for the first time in seven runs; WHO states that reported decreases
   "need to be considered within the context of insecurity incidents, **which may decrease
   surveillance reporting**"; and the national surveillance pillar now names "**the low reporting of
   community deaths and the low proportion of bodies swabbed**" among its main challenges.

Net: ρ_c **0.542 → 0.550**, ρ_d **0.713 → 0.720**. The attribution (§6) shows the data move is
−0.0004 on ρ_c and +0.0000 on ρ_d; the judgement move is +0.0074 and +0.0069.

---

## 1. Sources

### 1.1 In-repository — the only source of current-outbreak case and death figures

| File | Use |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **Every** case and death figure in this run. 219 DRC rows, 2026-05-14 → 2026-12-27. Columns used: `national_cumulative_confirmed_cases`, `..._confirmed_deaths`, `..._recovered_cases`, `national_suspected_cases_in_isolation` |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance: `insp_fallback`, `insp_gap_fallbacks`, `github_parser_conflicts`, `parser_preferred_dates` |
| `scripts/underreporting_cfr_deconv_2026-09-15.py` | The **vetted** delay-adjusted-CFR estimator, imported **unmodified**; only `ANCHOR`, `SERIES_END`, `PROVISIONAL` are overridden |
| `forecasts/underreporting/2026-12-22_full.csv` + `reasoning/2026-12-22_underreporting-full.md` | The prior for this task (§3, §6). No `prior_forecasts/` mount exists in this session; the previous estimate was read from the repository itself |
| `data/processed/uganda/` | Read and **not used**: Uganda's outbreak ended 2026-07-28 and enters only the spillover task |

### 1.2 Data-quality findings this run

(a) **The anchor is two days behind the series end — the first time in seven runs.** The
2026-12-26 and 2026-12-27 rows carry no confirmed case or death value. Both come from INSP scrape
fallbacks whose `national_cumulative_confirmed_cases` / `..._deaths` values are **daily increments**
(47/34 on 12-26, 59/26 on 12-27) far below the cumulative levels; the pipeline correctly left both
columns blank, so the anchor does not move past 2026-12-25.

(b) **A scrape artefact entered the isolation column.** The 2026-12-26 row carries
`national_suspected_cases_in_isolation = 229` against 846 the day before and 900 the day after
(−72.9% then +293%). That is not a plausible one-day movement of a national isolation census. It
touches **neither** confirmed column and enters no quantity in this build (the funnel diagnostic is
read at the anchor). It is nonetheless a reminder that the fallback path can still deposit a bad
value, and it is one of the two reasons the death shock is cut only by 0.001 rather than more.

(c) **The ledger has been backfilled since the last run.** At the 2026-12-22 cutoff the 2026-12-19
row carried only recovered and isolation values; it now carries 13 637 / 6 843, as do 12-20 … 12-25.
This is a *late-arrival* phenomenon and belongs to the late-reporting task — it is recorded here
because it is why the attribution script reconstructs "last run's data" by truncating at last run's
anchor (§6), and because it is evidence that the current two-day gap is a reporting-calendar artefact
rather than a surveillance failure.

(d) **Increment reconciliation 13/14.** Seven new mirror-vs-scrape conflict dates (12-19 … 12-25),
14 rejected values on the confirmed columns; 13 equal the ledger's own daily increment exactly. The
one exception is 2026-12-24 deaths (parser 43, ledger increment 47). Zero column misreads, zero
harmonisation-type level conflicts, zero monotonicity breaks, and the 2026-10-30 ±314 Ituri episode
has not repeated in **56 days**.

(e) **Last run's anchor row is unrevised** — 2026-12-18 still reads 13 566 / 6 800 / 3 815 / 1 036 in
all four columns. Eleventh consecutive clean retrospective validation.

(f) **The left-hand funnel is still dark.** `national_cumulative_suspected_cases` and
`..._under_investigation` last carried a value on 2026-08-05 (142 days); `..._suspected_deaths` on
2026-07-11 (167 days). "Suspected cases never tested" therefore **cannot be assessed from the
repository**; it is carried entirely by external indicators and by uncertainty #8.

(g) **Two official case streams disagree with each other.** AFRO31's DHIS2 line list *by week of
symptom onset* gives 373 (week 46) and 359 (week 47) against the ledger's report-date increments of
442 and 454 — ratios of **0.844** and **0.791** in weeks the report no longer calls incomplete. This
is a *within-system* completeness gap of 16–21%, not a measure of truth (our target is relative to
true cases, and the ledger uses the national sitrep aggregate), but it is a direct reason **not** to
narrow the case interval further.

### 1.3 What the ledger says about itself, at the anchor

| quantity | value |
|---|---|
| cumulative confirmed cases | **14 001** |
| cumulative confirmed deaths | **7 066** |
| crude CFR D/C | **0.50468** (0.50125 last run) |
| recovered | 3 945 |
| outcome-resolved share (D+R)/C | **0.78644** (2 990 cases pending at the anchor). At AFRO31's own cut-off the ledger gives 13 278 − 6 635 − 3 729 = **2 914**, and AFRO31 states "Outcome for the remaining **2914** cases is still pending or not yet recorded" — an exact match |
| D/(D+R) | **0.64172** — AFRO31 states "Among cases with a documented outcome … CFR is 64%" |
| 7-day rates at the anchor | 62.1 cases/day, 38.0 deaths/day |
| isolation census | 846 (funnel ratio 13.61 d, from 17.80 d) |

### 1.4 Method sources (web — methods only)

| # | Source | Used for |
|---|---|---|
| M1 | Nishiura H., Klinkenberg D., Roberts M., Heesterbeek J.A.P. 2009, *PLoS ONE* 4(8):e6852, in the Epiverse-TRACE `cfr` form — <https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html> | `u_t = Σ_i Σ_j c_{i−j} f_j / Σ_i c_i`; cCFR = (D_t/C_t)/u_t |
| M2 | Russell T.W., Golding N., Hellewell J., et al. 2020, *BMC Medicine* 18:332 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC7577796/> | "the ratio of this baseline CFR to our estimate of the dCFR … can be used to derive a crude estimate of the proportion of symptomatic cases that go unreported". Their form fixes ρ_d = 1; generalised here to **ρ_c = ρ_d · p_bench / p_obs** |
| M4 | The M2 identity per 4-week window, recombined | ρ_c,w = clip(ρ_d·p_bench/p_obs,w ≤ 1); ρ_c = Σ_w ΔC_w / Σ_w (ΔC_w/ρ_c,w) — the true-case-weighted (harmonic) mean |
| M5 | Gibbons C.L., Mangen M.-J.J., Plass D., Havelaar A.H., et al. 2014, *BMC Public Health* 14:147 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4015559/> | The surveillance pyramid: **under-ascertainment** × **underreporting**; and "MF = 100/(percentage reported …)", which is literally the CSV's `underreporting_factor` |
| M6 | Lipsitch M., Donnelly C.A., Fraser C., et al. 2015, *PLOS NTD* 9(7):e0003846 — <https://journals.plos.org/plosntds/article?id=10.1371%2Fjournal.pntd.0003846> | "The CFR will typically be higher among detected cases than among the entire population of cases" — why the CFR excess measures missing mild cases |
| M7 | Nyenswah T.G., et al., *MMWR* 2014;63(46):1072–6 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC5779509/> | The multi-stream test of whether an observed change is real or an ascertainment artefact (§4.5) |
| M3 | Jarvis C.I., et al. 2022, *PLOS Comput Biol* 18(5):e1008800 | Cited as a method that **cannot** be applied: it needs case-investigation records naming infectors, which the repository does not hold |
| B1 | WHO Ebola Response Team, *NEJM* 2014;371:1481–95, Table 2 | Delay pmfs: hospitalisation→death **4.2 ± 6.4 d**; hospitalisation→discharge 11.8 ± 6.1 d |

### 1.5 Benchmark sources (web — historical outbreaks and CFR benchmarks)

Unchanged. A targeted search on **2026-12-29** again found **no new BDBV CFR study, no serosurvey
and no capture–recapture analysis** for this outbreak, and **no WHO RRA v6**. The complete table is
reproduced in `reasoning/2026-12-22_underreporting-full.md` §1.5; the load-bearing entries are:

| # | Source | Verified content |
|---|---|---|
| B3g | de Padua B., Akhmetzhanov A.R., *Emerg Infect Dis* 2026;**32(10)** — <https://wwwnc.cdc.gov/eid/article/32/10/26-1175_article> | The only **ascertainment-adjusted** BDBV CFR: **31.4%** pre-intervention, **25.1%** post; ~**15%** of cases under-ascertained; serosurvey cross-check implying a reporting rate of **0.79** |
| B3a / B3b | Wamala 2010; MacNeil 2010 | Uganda 2007 BDBV: 39/116 (34%); 17/43 (40%) |
| B3c | Kratz T. et al., *PLOS One* 2015 (2012 Isiro, DRC BDBV) | 34 fatalities (54.8%); "**CFR of ETC cases (all confirmed) was 50.0%**" |
| B3d / B3e / B3f | Izudi 2024; Nyakarahuka 2016; Paasi 2025 | Species-specific pooled BDBV CFR **32.8%**, **34%**, **24.8%**; B3f's **+3.8 pp/day** diagnostic-delay coefficient |
| B4 | WHO 2018–2020 North Kivu–Ituri final tally | Confirmed share of known deaths ≥ **0.931** — the mature-response analogue |
| B5 | Medley A.M. et al., *MMWR* 2020;69:14–19 | DRC's *probable* class includes an unswabbed dead suspected case — such deaths are excluded from the confirmed column **by construction** |
| B6 | Dalziel B.D. et al., *PLoS NTD* 2018;12(1):e0006161 | District reporting rates **0.27–0.68** in Oct 2014 rising to ≥**0.83** by Mar 2015 — the "maturing response" premise |
| B9 / B12 / B13 | Gayedyu-Dennis 2022; Worden 2019; Warsame 2023 | 6% unrecognised symptomatic EVD; DRC-specific reported proportion **0.68–0.96**; oral-swab collection 93.6% complete for community deaths, insecurity raises the odds of an unsuccessful burial **1.73×** |
| B14 / B15 | Dean 2016; Bower & Glynn 2017 | Bracket the asymptomatic share between ~3% and ~25% — used only to bound the X1 denominator mismatch (§4.7, uncertainty #10) |

### 1.6 This outbreak's surveillance indicators and external ascertainment estimates (web)

| # | Source | Verified content used |
|---|---|---|
| **X31** | **WHO AFRO, *Bundibugyo virus disease outbreak, DRC \| Kenya \| Nigeria — Weekly External Situation Report 31, data as of 13 December 2026*** (listed 2026-12-23) — listing page <https://www.afro.who.int/countries/democratic-republic-of-congo/publication/who-afro-situation-report-ebola-virus-disease-outbreak-drc-kenya-nigeria-06-31>, PDF <https://iris.who.int/server/api/core/bitstreams/6825994d-efc1-49d8-b878-077160b2ab87/content> (**retrieved and text-extracted 2026-12-29**; the `…/bitstreams/<uuid>/download` URL returns HTTP 403) | ***NEW, PRIMARY, AND THE WHOLE OF THIS RUN'S MOVE.*** Cumulative row at 2026-12-13: "**13 278** confirmed cases, including **6635** confirmed deaths (crude CFR 50%)"; "**3729** recoveries"; "**1 102** cases in isolation/treatment"; bed occupancy 61.5%; **32 169** contacts under follow-up; 69 health zones affected, **41** with active transmission; **35** testing sites (31 reporting daily). Weekly: "437 confirmed cases and 250 confirmed deaths … compared with 474 cases and 302 deaths in week 49"; "The cumulative totals **also include one case and one death retrospectively added in Nord-Ubangi**". Deaths: "Community deaths fell from 194 in week 49 to **150** in week 50 … the proportion of deaths occurring in the community decreased from 64.2% to **60.0%**, the lowest since week 46". Case detection: community deaths were **150 of 437 = 34.3%** of confirmed cases. Burials: "SDB completion remained above 90% during week 50, with **1448 of 1551 requests (93.4%)** completed, compared with **1064 of 1128 (94.3%)** on the six days with data in week 49 (**the national database was revised after the previous report, which gave 84.5% for week 49**), while refusals rose from 40 to **90**"; Ituri 635/664, Nord-Kivu **735/788 (93.3%)**, Haut-Uélé 19/19, Bas-Uélé 10/11, Tshopo **49/69 (71.0%)**; on 13 December "in Ituri, **63 of 75 death alerts (84%)** led to an SDB and **68 of 73 bodies were swabbed**"; "in Bas-Uélé, **none of the 16 death alerts** led to an SDB and two bodies were swabbed"; Nord-Kivu "performed 70 burials for 85 new death alerts and 83 carried over … and 78 burials were postponed". Alerts: "**33 826 alerts** … a decrease of 4.5% … **All alerts were verified**. A total of **3550 alerts (10.5%)** were validated as suspected cases, of which **3061** were investigated; **1826 of these (59.7%)** were isolated and transferred to a treatment centre within 24 hours, compared with **48.6% (1671 of 3438)** in week 49"; the national pillar lists "refusals of isolation and transfer (38 suspected cases not isolated in Tshopo over three days), community resistance, **the low reporting of community deaths and the low proportion of bodies swabbed**" as its main challenges. Contacts: "Follow-up performance improved slightly, from 80.6% … to **81.5%** … when **25 399 of the 32 169** contacts under follow-up in four provinces were seen"; "Nord-Kivu, with **77.6%** … (74.7% in week 49), now carries a contact workload **almost three times that of Ituri** (21 415 and 7891)"; Ituri 91.7%, Tshopo 94.1%, Haut-Uélé **74.3%** (79.0%); "close to one in five contacts was not reached each day". Laboratory: "**4101 samples** … **661 (16.1%)** positive … positivity was **13.1% (293 of 2233)** among new samples from live patients (13.8% the week before) … and **18.1% (160 of 882)** among post-mortem swabs (24.0% the week before)"; challenges include "the low proportion of bodies swabbed in Tshopo because of family refusals (**two of 14** on 13 December) and the low completeness (**23%**) of laboratory reports in Haut-Uélé". Onset: "confirmed cases … **373 in week 46 and 359 in week 47**. Data for weeks 48 to 50 are still incomplete due to delay between symptom onset and reporting (**median five days, 90th percentile: 14 days**)". Security: "activities at the Beni health zone office were suspended on 12 December"; "insecurity blocked response activities around cases in Teturi"; "Providers at the Masereka treatment centre were on strike"; arrears "three months … and more than four months"; and, directly on ascertainment, "**Some of these reported decreases need to be considered within the context of insecurity incidents, which may decrease surveillance reporting**". Caveat: "there might be some inconsistencies due to retrospective updates" |
| **X32** | **ECDC event page, update of 2026-12-23** — <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-23> (fetched 2026-12-29; mirrored at <https://www.ecdc.europa.eu/en/epipulse_event/2194>) | **NEW.** DRC **13 759 / 6 917 / 890 / 3 885** "as of 22 December 2026" with data "up until 21 December"; "**78.6%** of identified case contacts were under follow-up in the affected provinces" — the fifteenth reading of this indicator; provincial split Ituri 8 761/4 193, Nord-Kivu 4 233/2 423, Haut-Uélé 615/255, Tshopo 121/38, Bas-Uélé 13/4, Nord-Ubangi 11/2, Sud-Kivu 3/1, Sud-Ubangi 2/1 (sums **exactly** to 13 759/6 917); "Data reported by DRC … are **under continuous review and harmonisation**"; "given the gaps in epidemiological information and limited follow-up of contacts, **it is likely that the outbreak in DRC is larger than currently reported**" |
| **X1** | **epiforecasts, "Estimating the current size of the 2026 DRC Bundibugyo virus outbreak"**, dev build — <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/summary> and <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/national> (**both re-fetched 2026-12-29**) | **TWELFTH VINTAGE — X1 DID UPDATE. Data cut-off 2026-12-18; pages built 2026-12-22.** Infections to date: **30% 25 469–30 280, 60% 23 193–33 454, 90% 19 996–39 907**; **13 566** laboratory-confirmed cases by the cut-off; "roughly **1.5–2.9×** as many infections". Controls: `p_drc_national` (the DRC reporting fraction) 30% **0.525–0.636**, 90% 0.387–0.812; `death_ascertainment` 30% **0.879–0.915**, 90% 0.795–0.950; `death_confirmation` 30% 0.364–0.460; structural CFR per infection 30% 0.49–0.54; **delay-corrected confirmed-case CFR 48.3% (90% CrI 45.3–51.2%)** against a naive 50.1%. Diagnostics: the joint fit "passes the convergence checks with warnings", worst R-hat **1.03**, lowest bulk ESS 66, 2 divergences of 2000; **across all 12 fits the worst R-hat is 1.18** (onsets (DRC) fit, 227 divergences, lowest bulk ESS 10) |
| **X30** | **ECDC, *Overview of available modelling evidence to inform the scale and potential spread of Bundibugyo virus*, 17 June 2026** — <https://www.ecdc.europa.eu/sites/default/files/documents/modelling-evidence-bundibugyo-virus.pdf> (retrieved 2026-12-29) | **NEW TO THIS BUILD, AND USED ONLY AS CONTEXT.** "One model estimated that cumulative infections as of 13 June were between **3.0 and 10.2 times** the reported number of cases (90% credible interval)"; earlier estimates 1.2–2.4× (May) and 1.16× (90% CrI 0.4–2.7). Six months stale and an outbreak-**size** assessment, not a reporting-rate study, so it moves **no** parameter — but the trajectory 3.0–10.2× (June) → 1.5–2.9× (X1, now) is direct, this-outbreak corroboration of B6's maturing-response premise that holds D4's mean up (§4.6) |
| X28 | WHO, Disease Outbreak News *2026-DON636*, published 2026-12-18, data as of 2026-12-15 — <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON636> | Carried. **13 392 / 6 710 / 3 782 / 1 135**; contacts "31 873 across four provinces, with 23 713 seen (74.4%)". A DON item-URL probe re-run on **2026-12-29** finds DON636 (BDBV/DRC), DON637 (yellow fever) and DON638 (MERS, China) live and **DON639–647 returning HTTP 404**, so DON636 is still the newest BDBV DON |
| X27 | WHO AFRO *Weekly External Situation Report 30*, data as of 2026-12-06 — <https://iris.who.int/server/api/core/bitstreams/6ce445c7-f259-4196-b0d8-503bd9677e04/content> | Carried for the week-49 community share (194/302) and for the figures X31 **restates**: SDB completion 1017/1204 (84.5%) and 24-h isolation 1475/3005 (49.1%) |
| X25 / X22 / X4 / X7 / X10 / X11 | AFRO SitRep 29; AFRO SitRep 15; WHO DON 619, 622, 625, 630 | The earlier death-location splits in `s` (§4.3) |
| X16 / X17 / X3 / X12 / X20 / X23 | RRA v5 (2026-11-25); WHO news release 2026-11-27; IHR EC second meeting; DG's remarks 2026-11-17; CASRAI summary; EPI-WIN deck 2026-11-12 | ">80% of newly reported infections … detected outside known contact lists"; PHEIC maintained; "approximately **20%** of BVD cases … identified through the follow up of listed contacts"; "three- to four-fold" under-ascertainment; "Deaths are considered a more reliable indicator of epidemic growth, given higher relative ascertainment of fatal outcomes"; "more than 1000 contacts were lost to follow-up"; "over 65% of deaths occur in the community" |
| S1 | Kabasele D. et al., *MMWR* 2026;75:554–556, indicators as of 2026-08-21 | "**59%** of confirmed Ebola deaths are occurring outside an ETU"; **72%** of validated alerts laboratory-tested (target >90%) — still the only direct reading of the live-patient testing step, now **126 days** old |
| S5 / S6 / S9 | Verheyden et al. (medRxiv 2026.08.19.26360792v2); *MMWR* 2026;75(22); medRxiv 2026.07.28.26359162v2 | "no zone-specific ascertainment data"; "the true number of BVD deaths … is **unknown**"; Nord-Kivu zones have higher adjusted odds of a reported death, **OR 1.46 (95% CrI 0.99–2.14)** |

**Abstentions and non-use, recorded this run.**
(i) **No AFRO SitRep 32 exists at this cutoff.** The AFRO outbreaks-and-emergencies listing and the
DRC publications page show 15, 21, 23, 25, 26, 27, 29, 30 and **31**; 31 (data to 2026-12-13) is the
newest retrievable.
(ii) **No new BDBV DON**: the item-URL probe is reported above. DON636's figures are therefore
unchanged from last run and its row is used only as a corroboration.
(iii) **X31's SDB, swab, alert and sample figures are counts of BURIAL REQUESTS, BODIES, ALERTS and
SAMPLES**, not of cases or deaths. They enter only as **rates** (completion, positivity, swab
success) and as **ratios to the ledger's own confirmed-death increment**. No external count enters
any cumulative total.
(iv) **X31's "34.3% of cases identified only after death" is used as a DISCRIMINATOR, not as an
input.** It enters no arithmetic; it is the reason the case shock is narrowed (§4.5).
(v) From X1 only the **ratio** enters the arithmetic; `p_drc_national`, `death_ascertainment`,
`death_confirmation`, the structural CFR and the delay-corrected CFR enter only as **controls**
(§5).
(vi) **No new BDBV CFR study, serosurvey or capture–recapture analysis**; no WHO RRA v6; no new
EPI-WIN deck. `p_bench` is held for a **thirteenth** run.
(vii) The ECDC modelling assessment (X30) was newly located this run and is **context only** — see
its row above.
(viii) **Operational biological, laboratory and clinical material in X31 was skipped.** The report
contains diagnostic-platform, trial and treatment detail; none of it is read, summarised or used.
Only population-level surveillance indicators (counts of alerts, burials, contacts, samples and
their completion/positivity rates) are taken.
(ix) ECDC contact-follow-up readings before 2026-12-23 are **carried from this build's own prior-run
record**, not re-fetched; only the 2026-12-23 reading is new and independently verified.

### 1.7 Analysis scripts (this run)

| Script | Purpose |
|---|---|
| `reasoning/code/underreporting_evidence_2026-12-29.py` | Provenance audit; **independent derivation of `anchor_date` from the CSV text**; validation of the previous run's anchor row; the M1 delay-adjusted CFR with the full delay / post-mortem / joint-MLE / free-delay back-calculation battery; the M4 window decomposition; the M7 multi-stream test; the dark-indicator census; monotonicity and increment-reconciliation audits; the `s` segment table with **every external denominator cross-walked against the ledger**; the twice-deconvolved DON630 residual; the **fourth** scoring of the carried-forward rule; external row-level corroboration (AFRO31, DON636, ECDC, X1); the onset-vs-report-date comparison; the composition shift; the fifteen-reading ECDC follow-up series; the death-side pipeline; the alert cascade; security and access; and the D6 inputs. Imports `scripts/underreporting_cfr_deconv_2026-09-15.py` **unmodified** |
| `reasoning/code/underreporting_nowcast_2026-12-29.py` | 400 000-draw Monte Carlo (seed 20261229). Every judgement call is a named, documented constant in its PARAMETERS block. **Writes the CSV** and prints all the arithmetic and the sensitivity grid reproduced in §4 and §5 |
| `reasoning/code/underreporting_attrib_2026-12-29.py` | Attribution: the identical combination algebra under last run's parameters on last run's data (both seeds), last run's parameters on **this** run's data, and this run's parameters on this run's data, plus ten one-at-a-time swaps and eleven counterfactuals (§6) |
| `reasoning/code/underreporting_selfcheck_2026-12-29.py` | **231** automated validity / coherence / schema / precision / provenance / continuity checks on the output CSV — all pass (§8). It does not import the generator or the evidence script |

Run with `/usr/local/bin/python3` (numpy 2.5.3, scipy 1.18.1). No file outside
`forecasts/underreporting/`, `reasoning/code/` and this document was created or modified. No `git`
command was run.

---

## 2. Frame

* `forecast_date` = **2026-12-29**; information cutoff **2026-12-29T01:16Z**; nothing published
  after it is used.
* Country = **DRC** only. Other countries enter only through the spillover forecast.
* **`anchor_date` = 2026-12-25**: the latest date on or before the cutoff on which the DRC series
  reports either cumulative confirmed cases or deaths. The **2026-12-26 and 2026-12-27 rows carry
  isolation (and, on 12-27, recovered) values but neither confirmed column** (§1.2a), so neither
  qualifies. `anchor` = **14 001 confirmed cases, 7 066 confirmed deaths**. Derived from the CSV
  text by the evidence script and re-derived independently by the self-check script.
* **Target.** Of all true BDBV cases (by symptom onset) and deaths (by date of death) in DRC up to
  2026-12-25, whether or not ever tested, the fraction **ever** reported as a confirmed case or
  confirmed death — *including reports that arrive after the anchor*. Cases and deaths still in
  transit through the funnel are **not** underreporting here; they belong to the late-reporting
  task. The ledger's own backfill of 12-19 … 12-25 since last week (§1.2c) is an example of exactly
  what this target counts as *reported*.
* **"True cases"** means symptomatic BDBV disease meeting the case definition. Asymptomatic and
  paucisymptomatic infection is deliberately excluded (§4.7, uncertainty #10).

---

## 3. Evaluation of the 2026-12-22 forecast against what has since been reported

Ascertainment is never directly observed, so "evaluation" means: did the evidence the last run
leaned on hold up?

| What the 2026-12-22 run asserted | What has since been reported | Verdict |
|---|---|---|
| `q` cut 0.790 → 0.775 because SDB completion fell to **84.5%** in week 49 | AFRO31: "**the national database was revised after the previous report, which gave 84.5% for week 49**"; week 49 is **94.3%**, week 50 **93.4%** | **WRONG — and retracted by the same publication.** The cut is reversed (+0.015), docked 0.003 for new detail |
| Case shock widened 0.168 → 0.174 because the case-detection-at-death share jumped to **41%** and WHO called it "a deterioration of case detection" | Week 50: **34.3%** (150/437), ledger 34.2% — inside the 33–35% band of weeks 47–48 | **OVER-READ.** One week, not a level shift. The shock is narrowed to 0.169 |
| Leg B cut 0.790 → 0.782, chiefly on Ituri's "16 of 63 sampling failures" and a 92% → 70% death-alert→burial conversion | Ituri on 13 December: **63 of 75 death alerts (84%)** led to an SDB and **68 of 73 bodies swabbed (93%)** | **PARTLY WRONG.** Leg B restored to 0.787 |
| known/true cut on contact follow-up falling to 74.4% and on an Ituri contact-list cut | ECDC **78.6%**; AFRO weekly **81.5%**; the national pool **grew** 31 078 → 32 169 and Nord-Kivu's workload 18 728 → 21 415 while it improved to 77.6% | **PARTLY WRONG**, +0.0025 restored |
| The carried-forward rule is "a measured biased estimator", three errors all low (mean +0.0129) | Fourth scoring: carried 0.64238, measured **0.60000** → **−0.04238** | **WRONG CONCLUSION from three points.** Mean is now −0.00095 (sd 0.0288): the rule is **noisy**, not biased |
| "The ledger's provenance is the best it has been" | AFRO31 matches all four columns at 12-13 and its weekly counts reconcile **exactly** once its own stated retrospective addition is applied; ECDC matches all four at 12-21; X1's denominator matches at 12-18; 13/14 increments | **RIGHT, and stronger** |
| p_obs on "a plateau", span 0.0014 | p_obs **0.5132** (+0.0032); span **0.0024**; 7-day incremental CFR 0.5515 → **0.6115** | **PREMATURE.** The plateau reading does not survive the week; `P_OBS_LOGIT_SD` is held rather than cut |
| ρ_c 0.542, ρ_d 0.713 | This run: **0.550**, **0.720** | Both move up by less than a third of their 50% interval width — the revisions are material for the parameters and modest for the outputs |

**The lesson carried into this run's method, not just its numbers.** Two consecutive weeks have now
seen a single weekly indicator drive a parameter move that the next issue of the same publication
reversed. The response is (i) to take recoveries in the **shock** rather than in the **weights**
(§4.8), (ii) to dock the restoration of `q` rather than restore it in full, and (iii) to **widen**
`CONF_KNOWN_SD` even though the news on that parameter was good, because the news arrives in a
series that has now been restated twice.

---

## 4. The signals

The target decomposes, following Gibbons (M5), into **under-ascertainment** (never reaches the
system) × **underreporting** (reaches it, never recorded as confirmed). Five routes estimate the
case reporting rate ρ_c and one mechanistic build estimates the death reporting rate ρ_d; ρ_d also
enters two of the case routes, so the two metrics are coherent by construction rather than by
assertion.

### 4.1 D1 — delay-adjusted CFR versus the BDBV benchmark (→ **cases**)

**Signal: an elevated apparent CFR means missing non-fatal cases.** M6: "the CFR will typically be
higher among detected cases than among the entire population of cases."

**Why it is not just reporting delay.** The crude CFR 7066/14 001 = 0.50468 understates the CFR
among *resolved* cases because deaths among recent cases have not yet happened or been reported.
The M1 (Nishiura) estimator corrects exactly that: with the B1 hospitalisation→death pmf (mean
4.2 d, sd 6.4 d), the known-outcome fraction is **u_T = 0.9834**, so

> p_obs = (D/C)/u_T = 0.50468 / 0.9834 = **0.5132**.

Delay is therefore *removed* before any ascertainment inference, which is what keeps this task
separate from the late-reporting task.

**Corroboration of p_obs.**

| Control | Value | Reading |
|---|---|---|
| Nishiura M1 at the anchor | **0.5132** | the applied value |
| Joint deaths+recoveries Poisson MLE (κ̂ = 0.6089) | **0.5132** | agrees to **five decimals**, an **eleventh** consecutive run |
| Expanding window, last seven readings | 0.5108, 0.5109, 0.5115, 0.5118, 0.5111, 0.5121, **0.5132** | span **0.0024** (0.0014 last run), **non-monotone** — last run's "plateau" reading did not survive |
| 7-day incremental CFR | **0.6115** (0.5515 last week, 0.5885 before) | the quantity pulling the cumulative estimator up has risen again |
| Free-delay Poisson back-calculation, eight windows | θ ∈ **0.518 – 0.599** | still **entirely above** the applied value; **2 of 8** windows peg the delay sd at an optimiser bound (0.50 d), so the shortest windows read a near-contemporaneous death:case ratio, not a delay-adjusted CFR |
| Delay-pmf battery | 0.5094 (fast 2.5/4.0) – **0.5132** (central) – 0.5241 (slow 9.0/5.0); onset-basis 7.5/6.8 → 0.5206 | spread −0.004 / +0.011 |
| Post-mortem-confirmation mixture, φ = 0.2 / 0.35 / 0.5 | 0.5117 / 0.5105 / 0.5094 | at most −0.004 |
| X1's independent delay-corrected confirmed-case CFR | **48.3% (90% CrI 45.3–51.2%)** | centre 3.0 pp below; its upper bound now nearly touches the applied value |

`P_OBS_LOGIT_SD` **held at 0.182**. Last run's *sole* widening ground — that the 41% detected-at-death
share made p_obs a contaminated measure of severity — has substantially reversed (34.3%), which
argues for a cut; but the level moved more this week than in any recent one (+0.0032, span widened,
incremental CFR 0.61), which argues for a widening. They cancel.

**The benchmark.** p_bench ~ Beta(mean **0.370**, sd **0.082**) — the BDBV CFR that *complete*
ascertainment would show. The mean rests on **B3g**, the only ascertainment-adjusted BDBV CFR, which
pools the two primary BDBV investigations at (39+34)/((116+62)/0.85) = **0.349** rather than their
uncorrected 73/178 = 0.410; it is held up from there by B3c's in-ETC 0.50 and B3f's +3.8 pp/day
diagnostic-delay coefficient, and kept near the case-weighted pool rather than the outbreak-level
pools (B3d 0.328, B3e 0.34, B3f 0.248). **Held for a thirteenth run**: no new BDBV CFR evidence of
any kind exists. AFRO31's restatements of *this* outbreak's crude CFR (50%) and resolved-outcome CFR
(64%) are quantities this build already computes from the ledger (0.50468 and 0.64172), not
complete-ascertainment benchmarks.

**The identity (M2, generalised).** Russell's form assumes perfect death ascertainment; here

> **ρ_c = ρ_d · p_bench / p_obs**, with p_bench/p_obs = 0.370/0.5132 = **0.7210**
> (last run 0.370/0.5100 = 0.7254).

At the drawn medians this route gives **D1 = 0.507** (50% 0.415–0.609; 90% 0.302–0.774).

### 4.2 D1b — the same identity per 4-week window (→ **cases**)

Applying one cumulative cCFR to 31 weeks assumes ascertainment was constant; B6 measured the
opposite. The identity is therefore applied per 4-week window and recombined as a **true-case-
weighted harmonic mean**, which is what "reported ÷ true" means for a cumulative total. The grid is
re-cut each run; with 226 days to the anchor it now starts **2026-05-16** and has **eight** windows.

| window | ΔC | p_obs,w | ρ_c,w/ρ_d |
|---|---|---|---|
| 2026-05-16 … 06-12 | 726 | **0.2579** | **1.0000 (CLIPPED)** |
| 2026-06-13 … 07-10 | 1138 | 0.4676 | 0.7913 |
| 2026-07-11 … 08-07 | 2336 | 0.5666 | 0.6530 |
| 2026-08-08 … 09-04 | 2313 | 0.5270 | 0.7022 |
| 2026-09-05 … 10-02 | 1920 | 0.4767 | 0.7761 |
| 2026-10-03 … 10-30 | 1972 | 0.5022 | 0.7367 |
| 2026-10-31 … 11-27 | 1840 | 0.5236 | 0.7067 |
| **2026-11-28 … 12-25** | **1747** | **0.5854** | **0.6320** |

Harmonic recombination (clipped) = **0.7155**; unclipped = 0.7237. The cumulative form (D1) is
0.7210, so D1b sits **0.8% below** D1. The grid covers **13 991 of 14 001 cases (99.9%)**.

**One window clips, and it is declared.** The re-cut grid reaches back to the first four weeks of
the outbreak, when deaths had not yet caught up with cases (p_obs,w = 0.2579 < p_bench), so that
window is clipped at ρ_c,w = ρ_d. That imposes an explicit **upward** bias on **5.2%** of the grid's
weight (last run: no clip; the run before: 7.5%). It is one of the reasons the build declines to
move weight back onto the CFR family this run (§4.8).

At the drawn medians, **D1b = 0.502** (50% 0.414–0.598; 90% 0.303–0.736).

### 4.3 D2 — community deaths, unsafe burials, the confirmed-only ledger (→ **deaths**)

ρ_d is built mechanistically as Gibbons' two legs:

> ρ_d = (confirmed / known) × (known / true), then a logit-scale structural shock.

**Leg 1 — confirmed/known.** Deaths inside a treatment centre are confirmed by construction. With
`s` = the share of **confirmed** deaths occurring **outside** a centre, `q` = P(a known
out-of-centre death is **ever** confirmed) and `a` = the centre share of **known** deaths,

> (1−a)q / (a + (1−a)q) = s  ⟹  a = q(1−s)/(s + q(1−s)),  confirmed/known = a + (1−a)q.

**`s` gains a measured week 50.** Its **weights are the repository's own confirmed-death
increments**; only the **shares** are external. Every denominator is cross-walked against the
repository's confirmed-death column:

* **X31 week 50:** 150 of 250 against the ledger's D(2026-12-13) − D(2026-12-06) = **251** — off by
  one, and **the report itself explains it**: "The cumulative totals also include one case and one
  death retrospectively added in Nord-Ubangi". The same +1 reconciles its weekly case count
  (437 against the ledger's 438). This is the first time a residual discrepancy in this build has
  been explained *by the source*;
* X27 week 49: 194 of 302 against **302** — exact; X25 week 48: 157/250 against **250** — exact;
  X25 week 47: 158/241 against **239** — off by 2; X22: 171/302 against **302** — exact; DON619's
  372 — exact; DON622's 482 — exact; DON625's 512 against **511** — off by 1; DON630's 720 against
  **718** — off by 2.

**The DON630 residual is unchanged** (twice-deconvolved on ledger weights throughout): the window
2026-10-28 … 11-17 carries 718 ledger deaths × 0.62778 = 450.7 community, minus overlap 1
(10-28 … 11-03, DON625) 238 × 0.65430 = 155.7 and overlap 2 (11-16 … 11-17, AFRO29 wk47)
85 × 0.65560 = 55.7, leaving **395 deaths, 239.3 community → 0.60581**.

| segment | confirmed deaths | share | basis |
|---|---|---|---|
| start … 2026-08-16 | 2378 | **0.60811** | extrapolated: two-source late-Aug base 0.57811 + uplift 0.03 |
| 2026-08-17 … 08-23 | 302 | **0.56623** | MEASURED — X22, denominator exact |
| 2026-08-24 … 09-24 | 1153 | **0.63795** | interpolated: midpoint of X22 (left) and DON619 (right) |
| 2026-09-25 … 10-06 | 372 | **0.70968** | measured, DON619 |
| 2026-10-07 … 10-20 | 482 | **0.63693** | measured, DON622 |
| 2026-10-21 … 11-03 | 511 | **0.65430** | measured, DON625 |
| 2026-11-04 … 11-15 | 395 | **0.60581** | derived — DON630, deconvolved twice, ledger weights |
| 2026-11-16 … 11-22 | 239 | **0.65560** | MEASURED — X25 week 47 |
| 2026-11-23 … 11-29 | 250 | **0.62800** | MEASURED — X25 week 48 |
| 2026-11-30 … 12-06 | 302 | **0.64238** | MEASURED — X27 week 49, denominator exact |
| **2026-12-07 … 12-13** | **251** | **0.60000** | **MEASURED — X31 week 50 (NEW)** |
| 2026-12-14 … 12-25 | **431** | **0.60000** | carried — **unmeasured, 12 days** |
| **total** | **7066** | **s = 0.62471** | (prior run 0.62827) |

Coverage: **directly measured 38.3%** of cumulative deaths (36.1% last run), derived 5.6%,
interpolated 16.3%, extrapolated 33.7%, carried 6.1%. "Unmeasured" (gap + tail) falls
**23.1% → 22.4%**, and the newest measured share is **12 days** stale.

**The carried-forward rule, scored a FOURTH time — and last run's conclusion about it was wrong.**
Last run carried week 49's 0.64238 over 2026-12-07 … 12-18 and declared the rule "a *measured*
biased estimator" after three positive errors. The measured value over the first 251 deaths of that
ground is **0.60000**, an error of **−0.04238** — the first with the opposite sign and the largest
of the four. Four scorings: **+0.00228, +0.02191, +0.01438, −0.04238; mean −0.00095, sd 0.02878**.
The rule is **noisy, not biased**; it is applied again, unchanged, to 6.1% of the weight, and the
noise is now carried where it belongs, in `CONF_KNOWN_SD`.

**`q` is RESTORED, 0.775 → 0.787.** The ground for last run's cut was retracted by its own source:

* week 49 SDB completion is restated **84.5% → 94.3%** (1064/1128) and AFRO31 says so explicitly;
  week 50 is **93.4%** (1448/1551); two-week pooled **93.8%**;
* Nord-Kivu, whose 78.3% was the most adverse provincial reading, is **735/788 = 93.3%**; Ituri
  635/664 = 95.6%;
* and the two steps *inside* `q` are, for the first time, measured on the same day in the same
  province: Ituri's death alert → SDB **63/75 = 84%** (70% a week earlier) and bodies swabbed
  **68/73 = 93%** (75% a week earlier), an **end-to-end product of 0.782**.

It stops at 0.787 rather than 0.790 because three items that were **not** in the pre-cut basis are
new and adverse: the national pillar now names "the low proportion of bodies swabbed" among its main
challenges; Tshopo swabbed **2 of 14** bodies on 13 December and completed 49/69 burials; Bas-Uélé's
**16 death alerts produced no SDB**; and SDB refusals rose **40 → 90** nationally. The applied value
sits essentially on Ituri's measured end-to-end chain (0.782), below the SDB headline (0.934) —
because a completed burial is not a successful swab and a successful swab is not a result linked
into the national confirmed-death column — and above the small-province tail, because Ituri and
Nord-Kivu carry ~94% of this outbreak's deaths.

Then with **s = 0.62471** and **q = 0.787**:

* a = 0.787 × 0.37529 / (0.62471 + 0.787 × 0.37529) = 0.29535 / 0.92006 = **0.32102**
* confirmed/known (mechanistic) = 0.32102 + 0.67898 × 0.787 = **0.85538**
* blended 0.75 / 0.25 with the mature-response analogue **0.878** = **0.86103**
* published centre = 0.86103 − 0.005 = **0.856** (prior run 0.849)

**Attribution of that +0.007** (generator's own grid): last run's `s` and `q` → 0.849; this run's
`s` with last run's `q` → **0.849**; both new → **0.856**. So **`q` contributes the whole +0.007 and
the re-segmentation of `s` contributes +0.000 at the published precision**. `s` falls (0.62827 →
0.62471) because the newly measured week-50 share (0.600) and the tail it carries sit below the
0.642 that was carried before, and a lower out-of-centre share raises confirmed/known — but by
only +0.0007 on the mechanistic leg (0.85467 → 0.85538 at q = 0.787) and +0.0005 after the 0.75/0.25
blend, which rounds away at three decimals.

**sd WIDENED 0.073 → 0.074.** Narrowing: measured coverage 36.1% → 38.3%; AFRO31 matches the ledger
on all four columns and reconciles its weekly counts exactly; the carry rule's claimed systematic
bias dissolved. Widening, and it dominates by a hair: the indicator this parameter rests on has been
**restated in two consecutive weeks** (+5.8 pp on week 48, then +9.8 pp on week 49), and `q` itself
has moved 0.775 → 0.790 → 0.775 → 0.787 in four weeks on successive issues of **one** weekly report.
A parameter whose evidence is revised by ten points a week is not as well identified as any single
week's reading suggests — and the newest measured share (0.600) is itself a 4.2 pp fall that may not
persist.

**Leg 2 — known/true, 0.832 → 0.833 (sd held at 0.086).** Deaths that never generate any alert.
Five named deltas that very nearly cancel:

| delta | value | basis |
|---|---|---|
| (a) contact follow-up recovered | **+0.0025** | ECDC 74.4% → **78.6%**; AFRO weekly 80.6% → 81.5%; AFRO's 13-December daily reading 25 399/32 169 = 79.0%. Crucially **not** a denominator artefact: the national pool **grew** 31 078 → 32 169 and Nord-Kivu's workload 18 728 → **21 415** while its performance rose 74.7% → **77.6%** |
| (b) the mortality net widened, measurably | **+0.0010** | burial requests per confirmed death **3.99 → 6.18**; post-mortem swabs per confirmed death **2.88 → 3.51**; post-mortem positivity **fell** 24.0% → 18.1% on a **larger** swab count (882 v 870) — the signature of a net catching more of what it looks for. All 33 826 alerts verified; validated share 9.7% → 10.5% |
| (c) WHO names community-death under-notification | **−0.0010** | the national surveillance pillar lists "**the low reporting of community deaths** and the low proportion of bodies swabbed" among its main challenges — the first explicit statement in this outbreak that community *deaths* are under-notified, which is precisely this leg's quantity (a death that generates no alert), not `q`'s |
| (d) insecurity unchanged to worse, and linked to reporting | **−0.0010** | "Some of these reported decreases need to be considered within the context of insecurity incidents, **which may decrease surveillance reporting**"; activities at the **Beni** health zone office — the focus of the outbreak — suspended on 12 December; Butembo-axis threats; activities blocked around cases in Teturi; a treatment-centre strike; arrears of three to four months; 38 suspected cases not isolated in Tshopo over three days |
| (e) composition shift intensified | **−0.0005** | Nord-Kivu took **68.4%** of new cases and **72.5%** of new deaths between ECDC's 12-15 and 12-21 updates (61.0% / 59.2% last run), led cases for a **fourth** week (272 v 153) and took **61.5%** of three weeks' deaths (48.7% in weeks 45–47), on a contact workload **2.7×** Ituri's. Smaller than it would otherwise be because Nord-Kivu's own indicators improved this week and because S9 finds Nord-Kivu zones have *higher* adjusted odds of a reported death (OR 1.46) |

> known/true = 0.832 + 0.0025 + 0.0010 − 0.0010 − 0.0010 − 0.0005 = **0.833**

Held up structurally by X3's "Deaths are considered a more reliable indicator of epidemic growth,
given higher relative ascertainment of fatal outcomes", and by the fact that ~57–71% of *confirmed*
deaths are community deaths — which proves community deaths reach and pass through the system at
scale rather than vanishing. The **sd is held**: the net's measured volumes bound its width better
than a week ago and the measured access gap (7 of 43 zones) did not recur (active-transmission zones
fell 43 → 41), but nothing in this build measures this leg directly and WHO has now said outright
that community-death reporting is low.

**Structural shock `RHO_D_SHOCK_SD` CUT 0.089 → 0.088**, the first cut in six runs. Narrowing: four
independent external sources match the ledger on **four different rows** — AFRO31 on all four
columns at 2026-12-13 (13 278/6635/3729/1102), DON636 at 2026-12-15, ECDC at 2026-12-21
(13 759/6917/3885/890, eight-province split summing exactly) and X1's denominator at 2026-12-18
(13 566) — and AFRO31's weekly counts reconcile **exactly** once its own stated retrospective
addition is applied; 13/14 increments; eleventh clean retrospective validation; zero monotonicity
breaks; zero level conflicts in 56 days. Widening, which is why the cut is only 0.001: the SDB
database revision (carried in `CONF_KNOWN_SD` instead), the two-day anchor gap, and the 12-26
isolation artefact.

**Result: ρ_d median 0.720** (50% 0.649–0.784; 90% 0.540–0.861) → factor **1.39** (90% 1.16–1.85).

### 4.4 D3 — funnel pressure, testing, contact-tracing gaps, access (shape the shocks)

Not a route of its own; it sets the structural shocks and bounds D5.

* **Contact follow-up — fifteen ECDC readings, plus two corroborating channels.** 87.2 (10-30) →
  84.0 → 83.9 → 82.7 → **69.8 (11-09)** → 79.7 → 85.5 → 80.9 → 83.1 → 81.6 → 85.1 → 81.2 → 81.6 →
  **74.4 (12-17)** → **78.6 (12-23)**. The 69.8% remains the verified outlier (−3.82 sd from the mean
  of the other fourteen). The robust level is the mean of the **ten** post-dip readings, **81.17%**.
  AFRO31's weekly average rose to 81.5% and its 13-December daily reading is 79.0%; all provinces
  remain below the ≥95% target and Haut-Uélé **fell** 79.0% → 74.3%.
* **The alert cascade, re-measured.** 33 826 alerts in week 50 (−4.5%), **all verified**; 3550
  (10.5%) validated; 3061 investigated; **59.7% isolated and transferred within 24 hours** against a
  restated 48.6% in week 49 — the first improvement in this build's record of that indicator, though
  "four in ten investigated suspected cases are still not isolated and transferred within 24 hours".
* **The detection mix unwound.** Post-mortem swab positivity fell **24.0% → 18.1%** on a larger swab
  count, while live-patient positivity fell **13.8% → 13.1%**. The first is favourable (a wider
  mortality net); the second is mildly adverse and is carried in leg B.
* **Suspected cases never tested.** S1's 72% of validated alerts laboratory-tested is still the only
  measurement of that step, now **126 days** old; the ledger's suspected-case columns have been dark
  for 142–167 days, so **this signal cannot be re-measured from the repository**.
* **In-repo proxy — the census.** Funnel ratio over the last 17 days: 1082, 1053, 1083, 1082, 1102,
  1104, 1135, 1135, 1143, 1036, 909, 946, 890, 929, 909, 874, **846**; the ratio to the 7-day
  confirmation rate is **13.61 d** (17.80 d last run). AFRO31 independently reports 1102 in isolation
  on 13 December against 970 on 6 December — the ledger's own values — so the census rose through
  week 50 and fell back through week 51.
* **Access and insecurity.** See §4.3(d). Refusals "of swabbing, of decontamination, of the securing
  of bodies and of transfer to treatment centres were again reported".
* **Count harmonization.** ECDC still says DRC data are "under continuous review and harmonisation";
  AFRO31 repeats "there might be some inconsistencies due to retrospective updates" and, this week,
  **quantifies one** (the Nord-Ubangi +1). The one concrete level episode (+314 then −314 Ituri
  deaths) has not repeated in **56 days**.

### 4.5 The M7 test — is the ledger's movement real, or is ascertainment changing?

Nyenswah's test: if independent streams move together, the change is real; if they diverge,
ascertainment may be moving. Two weeks before the anchor → at the anchor:

| stream | 2026-12-11 | 2026-12-25 | change |
|---|---|---|---|
| confirmed cases/day | 70.0 | 62.1 | **−11.2%** |
| confirmed deaths/day | 40.9 | 38.0 | **−7.0%** |
| recoveries/day (lagging) | 21.4 | 18.6 | −13.3% |
| isolation census | 1083 | 846 | −21.9% |

All four streams move the same way, and the external discriminator now agrees with them. Last run
the case curve was falling while the share of cases found only at death rose to 41% — the signature
of deteriorating live-case detection. This week reported incidence is still falling **and** the
detected-at-death share has fallen back to **34.3%**, while post-mortem positivity fell and live
positivity was roughly flat. That combination is consistent with a genuinely declining epidemic
rather than with a decaying case-finding system, which is why the case shock is narrowed rather than
the ρ_c centre moved by fiat.

**The one caution WHO itself raises** is recorded in the shock, not ignored: "Some of these reported
decreases need to be considered within the context of insecurity incidents, which may decrease
surveillance reporting."

### 4.6 D4 — external analogue prior on the EVD case reporting rate (→ **cases**)

Beta(mean **0.608**, sd **0.133**), mean **held for an eighteenth run**; weight **held at 0.17**.
Anchors: Gignoux capture–recapture 0.26 (0.34 on the union of lists); CDC/Meltzer 0.40; B6's Sierra
Leone districts 0.27–0.68 in Oct 2014 rising to ≥0.83 by Mar 2015; Scarpino 0.83; B12's DRC-specific
0.68–0.96; B9's 6% unrecognised symptomatic EVD; B3g's species-matched 0.85 (95% CrI 0.68–0.97) with
a serosurvey cross-check at 0.79.

B6's "maturing response" premise — the main reason the mean sits as high as 0.608 — gained a new, if
stale, this-outbreak corroboration this run: **X30** (ECDC, 17 June 2026) reported this outbreak's
own infection multiplier at **3.0–10.2×** in mid-June, against X1's **1.5–2.9×** now. That is a large
improvement over six months and is exactly what the premise asserts. It does **not** move the mean,
because the document is six months old and is an outbreak-size assessment rather than a
reporting-rate study. Pulled the other way by the epicentre sitting in the province with the largest
contact workload and the weakest follow-up. Drawn median **0.614**.

### 4.7 D5 and D6 — this outbreak's own funnel, and the external estimate of its ascertainment

**D5 — the measured surveillance funnel, two Gibbons legs.**

*Leg A* = P(a true symptomatic case ever becomes a validated alert), re-derived by the **same
established formula** on a fifteenth reading:

> `CONTACT_FU_NOW` = mean(0.797, 0.855, 0.809, 0.831, 0.816, 0.851, 0.812, 0.816, 0.744, **0.786**)
> = **0.81170**
> follow-up ratio = 0.81170 / 0.872 = **0.93085**  *(last run 0.93412)*
> follow-up multiplier = 1 − (1 − `EVER_RECOVERY`) × `F_CONTACT_ROUTE` × (1 − ratio)
> = 1 − 0.5 × 0.20 × 0.06915 = **0.99308**
>
> security share = 1000 contacts lost (X12) / 30 130 under follow-up (X7) = **0.03319** (unchanged)
> security multiplier = 1 − 0.5 × 0.20 × 0.03319 = **0.99668**
>
> leg A mean = 0.750 × 0.99308 × 0.99668 = **0.7423**  *(last run 0.7426)*

with `CONTACT_FU_PREV` = 0.872 (ECDC 2026-10-30, the reading the original 0.750 was set against),
`F_CONTACT_ROUTE` = 0.20 (X3, re-measured by X16) and `EVER_RECOVERY` = 0.50.

**The held rule was vindicated.** Last run declined to re-base this rule on the single 74.4% reading,
priced the alternative at ≤0.001 of ρ_c, and said so. The reading has since recovered to 78.6%. Leg
A on the newest reading alone would be 0.7401 and on the last three post-dip readings 0.7398 — both
within 0.001 of ρ_c, as before. Leg A's **sd is CUT 0.117 → 0.116**, the first narrowing in five
runs, because a one-week collapse proving transient is direct evidence that the dip-robust estimator
is the right one for this series; the cut stops at 0.001 because Haut-Uélé fell to 74.3%, every
province is below target, and the ten post-dip readings still span 74.4–85.5.

*Leg B* = P(ever confirmed | validated alert) ~ Beta(**0.787**, **0.073**): mean **+0.005**, sd
**−0.001**. Four named deltas:

| delta | value | basis |
|---|---|---|
| the swab/burial collapse was retracted | **+0.0040** | week-49 SDB completion restated 84.5% → 94.3%; week 50 93.4%; Ituri's swab success 75% → **93%** (68 of 73) |
| the cascade's named weak point improved | **+0.0030** | 24-h isolation and transfer **48.6% → 59.7%**; validated share 9.7% → 10.5%; all 33 826 alerts verified; the testing network 32 → **35 sites** (31 reporting daily, capacity 5382/day) with the stated priority shifting "from expansion to consolidation" |
| the live branch is still softening | **−0.0015** | live-patient positivity 13.8% → **13.1%**; laboratory-report completeness in Haut-Uélé **23%**; S1's 72%-tested is 126 days old |
| refusals rose | **−0.0005** | SDB refusals **40 → 90**; 38 suspected cases not isolated in Tshopo over three days; 2 of 14 bodies swabbed there |

Drawn median of the product **0.589** (was 0.585). **Weight held at 0.15.**

**D6 — the external model-based ascertainment estimate for this outbreak.** X1 at its **twelfth
vintage** (cut-off 2026-12-18, pages built 2026-12-22). **Only the ratio is used.**

> M_median = midpoint of the 30% interval ÷ X1's own confirmed denominator
> = (25 469 + 30 280)/2 ÷ 13 566 = 27 874.5 / 13 566 = **2.0547×**  *(eleventh vintage 2.1281×)*
> M_90%low = 19 996 / 13 566 = **1.4740×**;  M_90%high = 39 907 / 13 566 = **2.9417×**
> X1's own implied log-sd from the tails = ln(2.9417/1.4740)/(2×1.645) = **0.2100**  *(was 0.2239)*

X1's denominator cross-walks **exactly** to the ledger at its cut-off (13 566).

**Target alignment.** X1's ratio is (confirmed *by the cut-off*) / (infections *to date*); the target
here is (*ever* confirmed) / (true cases with *onset* by the anchor). Two corrections, both raising
the ratio: (i) cases already onset but not yet confirmed will still be confirmed — at the anchor
confirmation rate of 62.1/day the in-transit pool is 3.1% (7 d), 4.4% (10 d) or 6.2% (14 d) of the
confirmed total, and **AFRO31 now measures that delay directly** (median 5 d, 90th percentile 14 d),
which brackets exactly that range; (ii) X1's denominator includes people infected but not yet
symptomatic, ~2.5–3.5% at a ~7-day incubation. Combined (1+0.031…0.062)/(1−0.025…0.035) =
**1.057–1.100**, midpoint 1.078, applied as Normal(**1.08**, 0.05) truncated to [1.00, 1.20] —
**held**. Drawn median **D6 = 0.525**.

**log-sd 0.268 → 0.258.** X1's own component **narrows** 0.2239 → 0.2100, and the extra (non-X1)
component **widens** 0.148 → **0.150**: X1 published a fresh vintage, so none of the staleness
widening of two runs ago returns, but its lag to *this* anchor is **seven** days rather than six, and
across those seven days the ledger added 435 confirmed cases and 266 deaths; its cross-fit
diagnostics are also worse at this vintage (worst R-hat across all 12 fits 1.18, onsets (DRC) fit
with 227 divergences and bulk ESS 10), although the joint fit that produces the headline interval is
unchanged at R-hat 1.03. Total √(0.2100² + 0.150²) = **0.258**, at which the implied 90% multiplier
range is **1.34–3.14×**.

### 4.8 Weights and the structural shocks

**Weights: 0.26 D1 / 0.17 D1b / 0.17 D4 / 0.15 D5 / 0.25 D6 — ALL HELD.**

The case for moving 0.01 back onto D1 is that last run moved it off because the 41% reading re-opened
the question of whether the CFR signal D1 reads is severity or deteriorating case ascertainment, and
that reading has reverted. The case against — which wins — is threefold: a weight that round-trips on
one weekly indicator is chasing noise (the same objection this build raised to re-basing the
contact-follow-up rule, and the reason the recovery is taken in the shock); **D1b's grid clips one
window this run**, imposing an explicit upward bias on 5.2% of its weight, so the CFR family is if
anything slightly less clean than last week; and p_obs itself moved more this week than in any recent
one. The counterfactual is priced: moving the 0.01 back gives ρ_c 0.549 against the published 0.550 —
one thousandth.

**`RHO_C_SHOCK_SD` 0.174 → 0.169**, giving back most of last run's +0.006 and landing just below the
0.170 it held before that. Narrowing: every one of last run's four widening grounds eased or reversed
(the discriminator, contact follow-up, the cascade's weak point, the detection mix), and the ledger's
provenance is the best it has been. Widening, and why the narrowing stops at 0.005: the two official
case streams disagree by 16–21% (§1.2g); p_obs rose and its expanding window widened while the
back-calculation still sits entirely above it; WHO links reported decreases to insecurity; the first
D1b window clips; the anchor is two days behind the series end; the left-hand funnel is dark for 142
days; and S9's zone-level heterogeneity is unresolved with S5 confirming there is no zone-level
ascertainment data with which to resolve it.

Routes are combined on the **logit** scale. Everything is capped at `RHO_MAX = 0.97`.

---

## 5. Combination, cross-check and sensitivity

| route | weight | median ρ_c | 50% | 90% |
|---|---|---|---|---|
| D1 CFR-ratio | 0.26 | 0.507 | 0.415–0.609 | 0.302–0.774 |
| D1b window-decomposed | 0.17 | 0.502 | 0.414–0.598 | 0.303–0.736 |
| D4 external analogue | 0.17 | 0.614 | 0.517–0.705 | 0.378–0.817 |
| D5 surveillance funnel | 0.15 | 0.589 | 0.513–0.660 | 0.400–0.752 |
| D6 external model | 0.25 | 0.525 | 0.440–0.627 | 0.342–0.809 |
| **combined ρ_c** | | **0.550** | 0.490–0.612 | 0.410–0.710 |
| **ρ_d (D2 build)** | | **0.720** | 0.649–0.784 | 0.540–0.861 |

**Coherence.**

* realised ρ_d/ρ_c (median of the ratio) = **1.290**; the pure identity would require
  p_obs/p_bench = **1.387**. The combined estimate is therefore slightly *less* case-pessimistic
  than the CFR identity alone (the pure CFR route would give ρ_c = 0.519), because D4 and D5 sit
  above it while D1b and D6 sit below.
* The implied **effective complete-ascertainment CFR** is 0.5132 × 0.550/0.720 = **0.392**, against
  the p_bench prior mean 0.370 — inside the p_bench distribution, on its upper side.
* **Non-circular cross-checks on ρ_d** (invert the identity using a route that does *not* use ρ_d):
  via D4 → 0.608 × 0.5132/0.370 = **0.843**; via D6 → **0.729**; the D2 mechanistic build
  **0.720**. The D6 inversion now sits **0.009 ABOVE** the build, where last week it sat 0.014
  *below* and the week before 0.024 below. The two have **crossed**, which is the tightest this
  cross-check has been; it says the direction of last week's ρ_d cut was wrong and this week's
  restoration is about the right size.
* **External coherence checks on constructs X1 publishes directly.** X1's `p_drc_national` (its DRC
  case reporting fraction) has a 30%-interval midpoint of **0.581** against this build's ρ_c
  **0.550** — this build is modestly more pessimistic, as it should be given D1/D1b. X1's
  `death_ascertainment` midpoint is **0.897** against this build's known/true **0.833** — again more
  pessimistic. (X1's `death_confirmation`, midpoint 0.412, is **not** the same construct as
  confirmed/known: it is per infection, not per known death, so it is not compared.)
* **External coherence check on the ledger.** AFRO31 states community deaths were 34.3% of week-50
  confirmed cases; the ledger's own week-50 numbers are 438 confirmed cases and 150 community deaths
  → **34.2%**. AFRO31's resolved-outcome CFR of "64%" equals the ledger's 0.64172 at the anchor.
* **Implied totals** (context only; the CSV reports rates and factors): true cases ≈ **25 472**
  (90% 19 718 – 34 184), ~**11 471** never reported; true deaths ≈ **9 812** (90% 8 209 – 13 090),
  ~**2 746** never reported; implied true crude CFR **0.385** against the reported 0.50468.
* **External scale check.** X1's infection median at its 2026-12-18 cut-off is **27 875**; this
  estimate's true-*case* median at that same date (13 566 ÷ 0.550) is **24 680**. Lower, as it must
  be, because this task's denominator excludes asymptomatic and pre-symptomatic infection (B14/B15).
* **The external community-death statements continue to bracket the measurements.** X23's "~65%",
  X20's "over 65%" and X12's "two-thirds" sit above the death-weighted cumulative `s` = 0.625 —
  which is what a cumulative average should show when its earliest measured segments (0.566, 0.606)
  are its lowest — and X31's week 50 (0.600) sits below them, consistent with its statement that
  this is "the lowest since week 46".

**Sensitivity (medians, from the generator's own grid).**

| lever | value → ρ_c |
|---|---|
| p_bench | 0.248→0.475 · 0.314→0.517 · 0.349→0.539 · **0.370→0.551** · 0.410→0.575 · 0.483 (X1's delay-corrected cCFR)→0.620 · 0.515 (X1's structural CFR/infection)→0.639 |
| p_obs | 0.460→0.573 · 0.5047 (crude)→0.552 · 0.5100 (last run)→0.550 · **0.5132→0.549** · 0.5206 (onset basis)→0.545 · 0.5241 (slow pmf)→0.544 · 0.5991 (top of the back-calculation)→0.517 |
| D6 multiplier | 1.40→0.612 · 1.4740→0.600 · 1.80→0.563 · **2.0547→0.544** · 2.1281 (11th vintage)→0.540 · 2.25→0.533 · 2.9417→0.504 · 3.50→0.487 · 4.00→0.476 |
| D4 mean | 0.50→0.529 · 0.55→0.538 · **0.608→0.548** · 0.70→0.565 · 0.79→0.585 · 0.85→0.602 |
| D5 leg A mean | 0.550→0.526 · 0.650→0.538 · 0.700→0.544 · 0.7398 (last three post-dip)→0.549 · 0.7401 (newest reading alone)→0.549 · **0.7423→0.549** · 0.750→0.550 · 0.800→0.556 |
| D5 leg B mean | 0.72→0.541 · 0.75→0.545 · 0.782 (last run)→0.549 · **0.787→0.549** · 0.80→0.551 · 0.85→0.557 |
| D6 weight | 0.00→0.550 · 0.12→0.550 · **0.25→0.549** · 0.35→0.548 · 0.50→0.544 |

| lever | value → ρ_d |
|---|---|
| s (out-of-centre share) | 0.566 (X22 alone)→0.728 · 0.590 (S1 alone)→0.724 · 0.600 (X31 wk50 alone)→0.724 · **0.62471→0.720** · 0.62827 (last run)→0.720 · 0.64→0.718 · 0.70→0.710 · 0.75→0.705 |
| **q (ever-confirmed, known out-of-centre death)** | 0.63 (burial × sampling as read a week ago)→0.640 · 0.70→0.677 · 0.72 (S1 unshaded)→0.687 · 0.750→0.701 · 0.775 (last run)→0.714 · **0.782 (Ituri's measured end-to-end chain)→0.717** · **0.787 (applied)→0.720** · 0.790→0.722 · 0.845 (the RETRACTED figure)→0.748 · **0.934 (week-50 SDB at face value)→0.790** |
| known/true | 0.760→0.658 · 0.800→0.693 · 0.832 (last run)→0.721 · **0.833→0.722** · 0.880→0.763 · 0.897 (X1's `death_ascertainment` midpoint)→0.778 · 0.910→0.789 |
| `RHO_C_SHOCK_SD` → ρ_c 90% | 0.160 → width 0.297 · **0.169 (applied) → [0.409, 0.710], width 0.301** · 0.174 (last run) → width 0.302 · 0.180 → width 0.305 |

(The single-lever ρ_c/ρ_d values differ from the published medians by ≤0.002 because each lever is
re-drawn with the shock resampled; the published figures are the full joint draw.)

Three readings worth stating. First, **ρ_c is still far more sensitive to p_bench than to anything
measured**: the defensible span 0.248–0.515 moves ρ_c from 0.475 to 0.639, far more than any
indicator moved this week. Second, **the death side remains dominated by `q`**, whose defensible
range now spans ρ_d from **0.640** (the burial × sampling product as it was readable a week ago) to
**0.790** (week-50 SDB completion at face value) — the applied 0.787 is deliberately *not* at the
SDB face value, because that indicator measures requests completed, not out-of-centre deaths
confirmed. Third, **the 90% widths barely moved** (cases 0.302 → 0.300; deaths 0.318 → 0.321): this
run's news changed the *levels* and the *reasons*, not the amount of genuine uncertainty.

---

## 6. What changed versus the 2026-12-22 run — and an explicit attribution

| Quantity | 2026-12-22 | 2026-12-29 | Why |
|---|---|---|---|
| anchor_date / values | 2026-12-18, 13 566 / 6 800 (0 d gap) | **2026-12-25, 14 001 / 7 066 (2 d gap)** | Ledger. The 12-26 and 12-27 rows carry no confirmed column |
| p_obs | 0.5100 (logit sd 0.182) | **0.5132 (sd 0.182)** | Series. Expanding-window span 0.0014 → **0.0024**, non-monotone; 7-day incremental CFR 0.5515 → **0.6115**; eleventh five-decimal MLE agreement. sd **held**: last run's widening ground reversed, but the level moved |
| p_bench | 0.370 (sd 0.082) | **held** | No new BDBV CFR evidence of any kind; no RRA v6 |
| `s` | 0.62827, tail 416 deaths / 12 d | **0.62471, tail 431 / 12 d** | **AFRO SitRep 31**: week 50 becomes a MEASURED segment (150/250 = 0.600, the lowest since week 46); measured coverage 36.1% → **38.3%** |
| q | 0.775 | **0.787** | **RESTORED.** The 84.5% week-49 SDB reading that drove last run's cut was **retracted** by AFRO31 (restated 94.3%); week 50 93.4%; Ituri's end-to-end chain measured at 0.782. Docked 0.003 for the newly named bodies-swabbed weakness and refusals 40 → 90 |
| confirmed/known | 0.849 (sd 0.073) | **0.856 (sd 0.074)** | Centre: `q` **+0.007**, `s` **+0.000**. sd +0.001 because the underlying indicator has been restated in two consecutive weeks and `q` has round-tripped twice |
| known/true | 0.832 (sd 0.086) | **0.833 (sd 0.086)** | Five named deltas: contact follow-up +0.0025, mortality net +0.0010, community-death reporting −0.0010, insecurity −0.0010, composition −0.0005 |
| ρ_d shock | 0.089 | **0.088** | Four external sources on four rows, with the only residual discrepancy explained by the source itself; against the SDB revision, the two-day gap and the 12-26 artefact |
| **ρ_d** | 0.713, 90% 0.535–0.853, factor 1.40 | **0.720, 90% 0.540–0.861, factor 1.39** | Centre **+0.007**; the 90% width 0.318 → **0.321** |
| D4 | 0.608 (sd 0.133), weight 0.17 | **held** | X30 corroborates the premise but is six months stale |
| D5 legs | A 0.7426 (0.117), B 0.782 (0.074) | **A 0.7423 (0.116), B 0.787 (0.073)** | A: same formula on a fifteenth reading; sd cut because the dip-robust rule was vindicated. B: four named deltas, net +0.005 |
| **D6** | 0.510 (M 2.1281, log-sd 0.268, weight 0.25) | **0.525 (M 2.0547, log-sd 0.258, weight 0.25)** | **X1 published a TWELFTH vintage**: the multiplier FELL and X1's own interval narrowed; the extra component widens 0.148 → 0.150 on a 7-day lag |
| Route weights | 0.26 / 0.17 / 0.17 / 0.15 / 0.25 | **held** | §4.8 — the recovery is taken in the shock, not the weights |
| Case shock | 0.174 | **0.169** | The discriminator reverted; contact follow-up and the cascade recovered; the detection mix unwound |
| **ρ_c** | 0.542, 90% 0.401–0.703, factor 1.85 | **0.550, 90% 0.410–0.710, factor 1.82** | Centre **+0.008**; the 90% width 0.302 → **0.300** |
| New sources | AFRO SitRep 30, DON636, ECDC 12-17, X1 11th vintage | **WHO AFRO Weekly External Situation Report 31 (X31, primary PDF via the IRIS REST endpoint), ECDC 2026-12-23 (X32), X1's TWELFTH vintage, ECDC's June modelling assessment (X30, context only), the re-run DON probe, the AFRO sitrep-32 probe** | §1.6 |

**Attribution (`reasoning/code/underreporting_attrib_2026-12-29.py`, same algebra throughout).**

| Run | ρ_c median [90%] | ρ_d median [90%] |
|---|---|---|
| **A\*** last run's parameters, last run's data, **last run's seed** — must reproduce the 2026-12-22 publication | **0.542 [0.401, 0.703]** | **0.713 [0.535, 0.853]** |
| **A** last run's parameters, last run's data, this run's seed | 0.543 [0.402, 0.703] | 0.713 [0.535, 0.853] |
| **B** last run's parameters, **this** run's data | 0.542 [0.402, 0.702] | 0.713 [0.535, 0.853] |
| **C** this run's parameters, this run's data (**published**) | 0.550 [0.410, 0.710] | 0.720 [0.540, 0.861] |

A\* reproduces the 2026-12-22 publication **exactly** in the median and both 90% bounds; A vs A\* is
Monte-Carlo noise at N = 400 000; A/B/C are draw-comparable with one another; C reproduces this
run's CSV exactly. ("Last run's data" is reconstructed by truncating the series at last run's anchor,
because the ledger has since been **backfilled** over 12-19 … 12-22 — §1.2c.)

**The data move is −0.0004 on ρ_c and +0.0000 on ρ_d; the judgement move is +0.0074 on ρ_c and
+0.0069 on ρ_d.** Seven days, 435 new confirmed cases and 266 new confirmed deaths. **This is again
overwhelmingly a judgement run, and the judgements are responses to one primary document.**

One-at-a-time swaps out of B:

| swap | ρ_c [90%] | ρ_d [90%] |
|---|---|---|
| **conf/known 0.849 → 0.856 (q 0.775 → 0.787)** | **0.544 [0.404, 0.705]** | **0.719 [0.540, 0.859]** |
| conf/known sd 0.073 → 0.074 | 0.542 | 0.713 [0.535, 0.854] |
| known/true 0.832 → 0.833 | 0.543 | 0.714 [0.536, 0.854] |
| ρ_d shock 0.089 → 0.088 | 0.542 | 0.713 [0.536, 0.853] |
| D5 leg A 0.7426 → 0.7423 / sd 0.117 → 0.116 | 0.542 | 0.713 |
| D5 leg B 0.782 → 0.787 | 0.543 [0.402, 0.703] | 0.713 |
| **D6 → the twelfth vintage (2.0547, 0.258)** | **0.547 [0.407, 0.707]** | 0.713 |
| case shock 0.174 → 0.169 | 0.542 **[0.403, 0.701]** | 0.713 |

and the counterfactuals out of C: holding `q` at 0.775 gives ρ_d **0.714** and ρ_c 0.548 — i.e. **the
`q` restoration accounts for most of the death median's rise**; restoring `q` fully to 0.790 would
give ρ_d 0.722, and setting it at AFRO31's week-50 SDB face value (0.934) would give **0.797
[0.593, 0.927]** — the reason the build does not take burial completion at face value; setting it at
Ituri's measured end-to-end chain (0.782) gives 0.717, i.e. the applied value is within 0.003 of the
one directly measured chain available. Holding known/true at 0.832 gives ρ_d 0.719; holding the case
shock at 0.174 gives ρ_c 90% [0.409, 0.711]; moving 0.01 of weight back to D1 gives ρ_c 0.549;
holding D6 at the eleventh vintage gives ρ_c **0.545**, so **the fresh X1 vintage is the single
largest contributor to the case-side rise**; running leg A on the newest ECDC reading alone gives
0.549 — no material change, which is why the rule was held.

**Four honest observations.** First, **last week's build was wrong about the two things it leaned on
hardest, and both corrections came from the next issue of the same publication**. That is now twice
in three weeks. The structural response is not only to move the parameters back but to keep the
intervals essentially as wide as they were (90% widths 0.302 → 0.300 and 0.318 → 0.321) and to widen
the one dispersion parameter whose evidence was revised. Second, **`q` has now round-tripped
twice**: 0.775 → 0.790 → 0.775 → 0.787 on four successive issues of one weekly report whose own
figures were restated by 5.8 pp and then 9.8 pp. The right conclusion is not that 0.787 is correct
but that this parameter's evidence is noisier than any single week suggests. Third, **the
carried-forward rule's "measured bias" was an artefact of three draws**; the fourth is large and
opposite. A three-point estimate of a bias is not a bias. Fourth, **the non-circular cross-check on
ρ_d has crossed over** (the D6 inversion now sits 0.009 *above* the build, after 0.014 and 0.024
*below*), which is independent support for the direction and size of this week's death-side move.

---

## 7. Main uncertainties

1. **p_bench remains the single most influential assumption.** Its supported range is 0.248 (B3f) to
   0.50 (B3c in-ETC) — and to ~0.515 if X1's structural CFR per infection is taken literally — and
   that span moves ρ_c from 0.475 to 0.639, far more than anything measured this week. Thirteen runs
   without a new BDBV CFR study.
2. **`q` is the death side's dominant lever and its evidence base keeps being revised.** Its
   defensible range spans ρ_d 0.640–0.790. SDB completion measures *requests completed*, not *true
   out-of-centre deaths confirmed*; the one end-to-end chain that is measurable (Ituri, 13 December,
   0.84 × 0.93 = 0.782) is a single day in a single province, and the equivalent product a week
   earlier was 0.525. If the national chain is nearer the latter, ρ_d is overstated by ~0.08.
3. **Two consecutive weekly indicators have now been materially restated** (+5.8 pp, then +9.8 pp).
   Any parameter resting on a single week of AFRO's operational indicators should be treated as
   provisional, which is why `CONF_KNOWN_SD` widened in a week of good news.
4. **33.7% of `s`'s weight is still a pre-window extrapolation** resting on `S_EARLY_UPLIFT` = 0.03
   over the first 2378 deaths. It is the largest single unmeasured block in the death build and
   nothing this week touched it.
5. **The two official case streams disagree by 16–21%.** AFRO31's DHIS2 onset line list gives 373
   and 359 for weeks 46 and 47 against the ledger's 442 and 454. If the line list is the more
   complete record of *cases* and the sitrep aggregate double-counts or includes records the line
   list rejects, the ledger's denominator is overstated and ρ_c is *understated*; if the line list is
   simply incomplete, the gap means nothing for this target. The build cannot discriminate, and
   carries the ambiguity in the case shock.
6. **The composition shift is adverse, measured, and untracked by a cumulative estimate.** Nord-Kivu
   is now ~68% of new cases and ~72% of new deaths while carrying 2.7× Ituri's contact workload and
   the weakest follow-up (77.6%). A national cumulative ascertainment figure averages over a system
   whose epicentre has moved into its most loaded part; S9 says the death:case ascertainment ratio
   differs by ~1.25-fold between the provinces, and S5 confirms there is no zone-level ascertainment
   data with which to resolve it.
7. **One D1b window clips.** The first window of the re-cut grid (2026-05-16 … 06-12) reads
   p_obs,w = 0.2579 < p_bench and is clipped at ρ_c,w = ρ_d, an explicit upward bias on 5.2% of the
   grid's weight. The unclipped recombination (0.7237) is 1.1% above the clipped one (0.7155); the
   build publishes the clipped form, as it always has, and declares the direction.
8. **The left-hand funnel is dark for 142–167 days.** "Suspected cases never tested" cannot be
   assessed from the repository; S1's 72%-tested is 18 weeks old and is still the only direct
   reading of the live-patient testing step.
9. **D6 is one model.** Its multiplier alone spans ρ_c from 0.612 (1.40×) to 0.476 (4.00×), and it is
   the largest single contributor to this week's case-side rise. Its cross-fit diagnostics worsened
   at this vintage (worst R-hat 1.18 on the onsets fit).
10. **Denominator mismatch with X1.** X1's denominator is *infections*; this task's is *symptomatic
    cases*. B14/B15 bracket the asymptomatic share between ~3% and ~25% — too heterogeneous for a
    point adjustment, so only a transit/incubation correction of 1.08 is applied.
11. **Three external death denominators remain off the ledger** by 1, 2 and 2 deaths (DON625,
    DON630, AFRO29 wk47); AFRO31's is off by 1 and **explains why**. Shares are therefore applied to
    ledger weights throughout.
12. **Nothing in this build measures `known/true` directly.** The week's volumes (6.18 burial
    requests and 3.51 post-mortem swabs per confirmed death) bound the *width* of the alert net, not
    the fraction of true deaths inside it — and WHO has now stated that community-death *reporting*
    is low without quantifying it. Its sd stays the widest in the build.
13. **The security situation is deteriorating faster than any parameter here tracks**, and WHO has
    now said in terms that reported decreases may partly reflect reduced surveillance. The Beni
    health zone office, in the outbreak's focus, was suspended for a day during the reporting week;
    field workers are three to four months in arrears. If access collapses, ascertainment will fall
    much faster than a 0.0010 delta can express.
14. **The anchor is two days behind the series end**, and the backfill of 12-19 … 12-22 since last
    week shows the confirmed frontier moves retrospectively. That is a late-reporting phenomenon and
    not underreporting, but it means the anchor's own totals will themselves rise a little; the
    target is defined as *ever* reported, so this does not bias the estimate — it only makes the
    denominator of the diagnostic ratios slightly provisional.

---

## 8. Self-check

`reasoning/code/underreporting_selfcheck_2026-12-29.py` runs **231** checks against the published
file and the repository, without importing the generator or the evidence script. **All 231 pass.**

* `reporting_rate` ∈ (0,1], `underreporting_rate` ∈ [0,1), `underreporting_factor` ≥ 1 on **every**
  row and every column.
* Per metric the three quantities are the **same distribution** under the monotone transforms, for
  the median **and every bound**, with the bounds swapping sides:
  `underreporting_rate[loX] = 1 − reporting_rate[hiX]` and
  `underreporting_factor[hiX] = 1 / reporting_rate[loX]`, exact at the printed precision because
  rounding is done **once**, on `reporting_rate`.
* Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` holds on all six rows.
* Rates to 3 dp, factor to 2 dp; 6 rows; header matches the specification exactly (24 columns, no
  `horizon` / `days_from_anchor`) and is identical to the 2026-12-22 file's.
* `anchor_date` = **2026-12-25** re-derived independently from the CSV text; anchor values
  **14 001 / 7 066** re-read from the repository; the anchor is at or before the cutoff; and **no
  later row on or before the cutoff reports a confirmed case or death count** (2026-12-26 and
  2026-12-27 checked explicitly). The series end is re-derived as 2026-12-27 and the two-day gap
  confirmed.
* Case/death difference justified: ρ_c **0.550** < ρ_d **0.720** because the two metrics are missed
  by different mechanisms — fatal cases are caught by mortality surveillance (6.18 burial requests
  and 3.51 post-mortem swabs per confirmed death; 93.4% burial completion; 882 post-mortem swabs
  tested in the week), while non-fatal cases must present and be swabbed alive (four in ten
  investigated suspects still not isolated within 24 h, about one confirmed case in three found only
  after death, live-patient test positivity still falling, >80% of infections detected outside
  contact lists). The gap narrowed very slightly (ρ_d/ρ_c 1.295 → 1.290) because this week's good
  news reached both pipelines.
* Every CSV value traces to the method: the quantiles are the Monte-Carlo output of
  `underreporting_nowcast_2026-12-29.py` (seed 20261229, N = 400 000), whose every judgement is a
  named constant documented in its PARAMETERS block and reproduced in §4; the arithmetic for `s`,
  `q`, conf/known, known/true, leg A, leg B and D6 is printed by that script and reproduced in §4.3
  and §4.7; the attribution script reproduces both this run's and last run's published numbers from
  the same algebra.
* Every current-outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv` (or its
  metadata sidecar); every web input is cited in §1.4–§1.6 with a URL and a fetch date, and enters
  only as a benchmark, a composition share, a surveillance indicator, a contact-pool share or an
  external model ratio — **no external count enters any cumulative total**.

**This is a present-state nowcast of the share of cases and deaths never reported. It is distinct
from reporting delay (the late-reporting task) and it is not a four-week forecast of counts, regime
or spillover.**
