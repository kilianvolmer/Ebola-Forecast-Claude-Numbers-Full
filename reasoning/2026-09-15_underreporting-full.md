# Underreporting (ascertainment) nowcast — 2026 Bundibugyo Ebola outbreak

**forecast_date:** 2026-09-15
**Output CSV:** `forecasts/underreporting/2026-09-15_full.csv` (12 rows = 2 countries × 2 metrics × 3 quantities)
**Prior run:** `reasoning/2026-09-08_underreporting-full.md` / `forecasts/underreporting/2026-09-08_full.csv`
— used as a prior and explicitly revised (see §8), not copied.

This is a **present-state nowcast of the permanent undercount** — cases and deaths that will
*never* be captured by the confirmed-case ledger — keyed to `anchor_date`. It is **not** a
late-reporting / backfill estimate (counts that will arrive later), and **not** a +1..+4-week
forecast of counts, regime, or spillover.

---

## 1. Sources

### 1.1 In-repository outbreak data (the only source of outbreak figures)

| File | Content used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national daily cumulative **confirmed cases / confirmed deaths / recovered / suspected cases / suspected deaths / suspected in isolation / suspected under investigation**, 2026-05-14 → **2026-09-12** (113 report rows) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance. Three layers: (i) the `INRB-UMIE/BDBV2026-Data` GitHub per-indicator CSVs mirroring the **INSP RDC** daily SitReps — **authoritative**, running to **2026-09-10** for cases (**7022**), deaths (**3398**), recovered (**1671**) and suspected-in-isolation (**837**); (ii) `insp_gap_fallbacks` / `insp_fallback` HTML SitRep-grid scrapes filling the 18 dates the mirror lacks — **two of them new this run, 2026-09-11 (SitRep n°120) and 2026-09-12 (n°121)**; (iii) `insp_parser_preferred_overrides` — two dates (2026-08-08, 2026-08-25) where the INSP PDF parser was preferred over a conflicting mirror value. Newest SitRep referenced: **n°121**, <https://insp.cd/sitrep-n121-mvebdb-12-09-2026/> |
| `data/processed/outdated_INSP_reports.csv` | Superseded-SitRep ledger (3 entries, all ≤ 2026-07-02); no anchor-relevant report has been superseded |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda MoH dashboard snapshots for **2026-07-21** and **2026-07-28** |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new/cumulative confirmed cases, 2026-05-15 → 2026-07-28; **last new case 2026-06-21** |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | `dashboard_as_of_date = 2026-07-28`; `dashboard_updated_relative = "Updated 49 days ago"` (was "42 days ago" last run); `latest_cumulative_confirmed_cases = 20`; `latest_total_persons_tested = 3525` |

Both DRC (INSP/MoH SitRep, via the INRB mirror) and Uganda (national MoH dashboard) are
**national-authority** sources, so no aggregator reconciliation was required. The two
countries' latest reliable dates differ, so **anchors are per-country** (§3).
**No current-outbreak figure in this document comes from the web.** Web use was confined
to *methods and benchmarks* (§1.4), every one of which was re-fetched and re-verified this
run — which produced one new method citation, two new verbatim details, and two source
corrections (§1.4, §8).

**A deliberate abstention, recorded.** While re-verifying the Bundibugyo CFR literature, the
search index returned two 2026 publications about *this* outbreak (an EID early-release on
cross-border detection/notification timeliness in Uganda, and an ESCMID rapid assessment).
Neither was opened. The data discipline for this task is that outbreak figures come from the
repository and the web supplies only methods and benchmarks; fetching a live-outbreak paper
risks importing counts that cannot be reconciled against the in-repo ledger. They are noted
here so the omission is visible rather than silent.

### 1.2 The data-quality story of this run: the ledger now has *two* provenance tiers, and the anchor stops at the authoritative one

For the first time the combined CSV extends **past** the authoritative mirror. The mirror
ends at **2026-09-10** for every indicator used here; **2026-09-11 and 2026-09-12** come from
the HTML SitRep-grid scrape layer — the same mechanism that, for five weeks in August,
mapped values **positionally** into the wrong column slots.

**The 09-12 scrape claimed a garbage value, and the upstream pipeline caught it.**
`metadata['insp_fallback']['values']` for 2026-09-12 reads:

```
national_cumulative_confirmed_cases  = "7200"
national_cumulative_confirmed_deaths = "3475"
national_cumulative_recovered_cases  = "7"      <-- against a series standing at 1671 on 09-10
```

The combined CSV carries **no** recovered value on 09-12: the pipeline's own admissibility
filter discarded the `7`. That is genuinely good news about the ingest chain — and it is also
direct, dated evidence that the 09-11/09-12 rows are *scrape-layer* rows, not mirror rows.

Two things follow, and they point in opposite directions, so both are stated:

* **In favour of the two new rows.** Re-running this run's mutually-unique admissibility rule
  (`scripts/underreporting_cfr_deconv_2026-09-15.py`, section 0) assigns `7113 → C, 3437 → D`
  on 09-11 and `7200 → C, 3475 → D` on 09-12 uniquely and finds their labels already correct.
  The values also continue the series smoothly (+91, +87 cases; +39, +38 deaths).
* **Against.** One of the three values that same scrape produced was absurd. A layer that
  emits a 1-in-3 garbage rate on the date in question is not the layer to pin a published
  anchor to, and two of the six signals used below (the outcome-resolved share and the
  isolation-census funnel ratio) **do not exist** on 09-11 or 09-12 at all.

**Resolution: anchor at 2026-09-10** (§3), and quantify the cost. Section (11) of the deconv
script and the last line of the Monte-Carlo script show it: `p_obs` is **0.5066** at 09-10 and
**0.5051** at 09-12, and the combined DRC case reporting rate is **0.597** at 09-10 against
**0.599** at 09-12. The anchor is chosen for provenance; it does not buy a number.

**Validation of last week's anchor.** All four values the 2026-09-08 run reported at its
anchor (2026-09-05: C=6604, D=3175, R=1548, iso=851) are still carried unrevised — **4 of 4**
(deconv section 0b, asserted in the self-check). The August repair history remains stable:
every previously fallback-supplied row still re-identifies to the same labels.

### 1.3 What the ledger says about itself, at the anchor

| Indicator | Value | Note |
|---|---|---|
| crude CFR | **3398 / 7022 = 0.4839** | was 0.4808 on 09-05 |
| outcome-resolved share | **(3398+1671)/7022 = 0.7219** | **sixth** consecutive weekly rise (0.671 → 0.693 → 0.705 → 0.715 → 0.7219) |
| naive resolved CFR | 3398 / 5069 = 0.6703 | biased up: deaths resolve faster than discharges |
| deaths as a share of resolved outcomes | 0.6703 | falling again (0.6722 on 09-05) |
| suspected cases in isolation | **837** | series high is 896, on 2026-08-28 |
| pending investigations per confirmed case | 13 393 / 3973 ≈ **3.37** | both from 2026-08-04, the last date `suspected_cases_under_investigation` was published — now dark for **42 days** |
| `national_cumulative_suspected_cases` | 270 (2026-08-04) | dark **42 days** |
| `national_cumulative_suspected_deaths` | 91 (2026-07-11) | dark **66 days** |

### 1.4 Method and benchmark sources (web — methods and benchmarks only, never current-outbreak counts)

Every source below was **fetched and verified this run**; quotes are verbatim as returned.

| # | Source | What is taken from it |
|---|---|---|
| M1 | Nishiura H., Klinkenberg D., Roberts M., Heesterbeek J.A.P. 2009, *PLoS ONE* 4(8):e6852, delay-adjusted CFR, in the form implemented by the Epiverse-TRACE `cfr` package — <https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html> | Re-verified: `u_t = ∑_{i=0}^t ∑_{j=0}^∞ c_{i−j} f_j / ∑_{i=0} c_i`; corrected CFR θ estimated from `L(θ | C_t, D_t, u_t) = log(u_t C_t choose D_t) + D_t log(θ) + (u_t C_t − D_t) log(1−θ)` |
| M2 | Russell T.W., Golding N., Hellewell J., et al. 2020, *BMC Medicine* 18:332 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC7577796/> | Re-verified verbatim: "the ratio of this baseline CFR to our estimate of the dCFR for a given country can be used to derive a crude estimate of the proportion of symptomatic cases that go unreported". Their version fixes ρ_d = 1; generalised here to ρ_c = ρ_d·p_bench/p_obs |
| M4 | The M2 identity applied per 4-week window and recombined, motivated by B6's measured time-variation in reporting | ρ_c,w = clip(ρ_d·p_bench/p_obs,w ≤ 1); ρ_c = Σ_w ΔC_w / Σ_w (ΔC_w/ρ_c,w) — the true-case-weighted (harmonic) mean, which is what "reported ÷ true" means for a cumulative total |
| **M5** | **NEW this run.** Gibbons C.L., Mangen M.-J.J., Plass D., Havelaar A.H., et al. 2014, *BMC Public Health* 14:147 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4015559/> | The **surveillance pyramid**, verified verbatim: **under-ascertainment** is "the number of infections occurring in individuals that do not attend healthcare services for every case that attends"; **underreporting** is "the number of infected individuals attending healthcare services whose health event is not reported to the appropriate public health body for every attending case whose health event is reported"; and the **multiplication factor** is "MF = 100/(percentage reported or ascertained or estimated)". Also, on uncertainty: "Many of the studies from the literature review do not report uncertainty for MFs which gives a false impression that we are sure that these point estimates are correct" and "even small degrees of uncertainty in measuring individual components of UE can lead to wide ranges in incidence estimates" |
| M3 | Jarvis C.I., Gimma A., Finger F., et al. 2022, *PLOS Comput Biol* 18(5):e1008800 | Reporting estimator from transmission-chain data. **Cited as a method that could NOT be applied** (§4.4): it needs case-investigation records naming infectors, which the repository does not hold |
| B1 | WHO Ebola Response Team, *NEJM* 2014;371:1481–95 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4235004/> | Re-verified: onset→hospitalisation **5.0 ± 4.7 d**; hospitalisation→**death 4.2 ± 6.4 d**; hospitalisation→**discharge 11.8 ± 6.1 d**; CFR among cases with definitive outcome **70.8% (95% CI 68.6 to 72.8)** *(the prior run's re-fetch returned "69 to 73"; quoted here as returned this run — see §7.14)*. Also verbatim: "The true numbers of cases and deaths are certainly higher. There are numerous reports of symptomatic persons evading diagnosis and treatment, of laboratory diagnoses that have not been included in national databases, and of persons with suspected EVD who were buried without a diagnosis having been made." |
| B2 | CEPI, *Bundibugyo Virus — What it is and what it is not* — <https://cepi.net/bundibugyo-virus-what-it-and-what-it-not> | Re-verified: "Previous Bundibugyo outbreaks have had case fatality rates of **between 30 percent and 50 percent**" |
| B3a | Wamala J.F. et al., *Emerg Infect Dis* 2010;16(7) (Uganda 2007 BDBV) — <https://wwwnc.cdc.gov/eid/article/16/7/09-1525_article> | Re-verified: of 192 suspected cases, "42 (22%) were laboratory positive for the novel species; 74 (38%) were probable, and **77 (40%)** were negative"; "Overall, **39 of the 116 persons with confirmed and probable EHF died (CFR 34%)**". *(The negative count is quoted as returned this run; 42+74+77 = 193 ≠ 192, so the published breakdown is internally inconsistent by one. The load-bearing figure, 39/116, is unaffected — see §7.14.)* |
| B3b | MacNeil A. et al., *Emerg Infect Dis* 2010;16(12) (Uganda 2007 BDBV) — <https://wwwnc.cdc.gov/eid/article/16/12/10-0627_article> | Re-verified: "Fifty-six confirmed cases of EHF were identified"; "43 of these were diagnosed on the basis of positive test results from acute-phase specimens"; "Of the 43 cases confirmed from acute-phase samples, **17 deaths occurred, for a proportion of 40%**" → 0.395 |
| B3c | Kratz T. et al., *PLOS One* 2015 (2012 Isiro, DRC BDBV) — <https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0129333> | Re-verified: "**36 confirmed, 21 probable and 5 suspect cases, including 34 fatalities (CFR 54,8%)**"; "The CFR for community cases was 55.9%, i.e. **93.8% for probable** and **22.2% for confirmed** cases"; probable community cases included "those who died and had been buried, **preventing further laboratory testing**" |
| B3d | Izudi J., Bajunirwe F., *J Infect Public Health* 2024;17(1):25–34 — <https://www.sciencedirect.com/science/article/pii/S1876034123003581> | Re-verified: species-specific pooled CFR from 42 outbreaks in 16 countries: **Bundibugyo virus CFR = 32.8% (95% CI 25.8–40.2)**; Zaire 66.6%, Sudan 48.5%, Taï Forest 0%; overall pooled Ebola CFR **60.6% (95% CI 51.6–69.4)** |
| B3e | Nyakarahuka L. et al., *BMC Infect Dis* 2016;16:708 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC5124280/> | Re-verified: "*Bundibugyo ebolavirus* was the least severe" at **34%**; "The weighted average CFR of Ebola virus disease was estimated to be **65.0% [95% CI (54.0–76.0%)**, I²=97.98%]" |
| B4 | WHO, *Ebola 2018-2020 North Kivu–Ituri* final tally — <https://www.who.int/emergencies/situations/Ebola-2019-drc-> | Re-verified: "Total of **3481 cases (3323 confirmed, 158 probable)**. Of these, **2299 people died** and **1162 survived**" → confirmed share of known deaths ≥ (2299−158)/2299 = **0.931**, and by the B5 refinement below this is a **strict** lower bound |
| **B5** | Medley A.M., Mavila O., Makumbi I., et al., *MMWR* 2020;69:14–19 — <https://www.cdc.gov/mmwr/volumes/69/wr/mm6901a4.htm> | **Re-fetched at table-row level this run, which refines the previous reading.** DRC's **probable**-case criteria are four, not one: "Clinician suspects Ebola" (DRC only); "**Suspected case in a person who is dead and has an epidemiologic link to Ebola**" (DRC, Rwanda, South Sudan); "Suspected case in a person who is **alive** and has an epidemiologic link to Ebola" (DRC only); "Suspected case in a person who is dead with an epidemiologic link to a confirmed case" (DRC, Rwanda). **Confirmed** = "Suspected case of Ebola with an RT-PCR positive result". So a confirmed-only death ledger *does* structurally exclude unswabbed community deaths — but the probable class is **broader** than the dead-and-unswabbed class, which is why B4's 0.931 is a strict lower bound |
| B6 | Dalziel B.D., Lau M.S.Y., Tiffany A., et al., *PLoS NTD* 2018;12(1):e0006161 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC5806896/> | Re-verified: "Midline estimated reporting rate in Western Area Urban on Oct 20, 2014 was **0.68 (credible interval: {0.45, 0.73})**", with **0.55, 0.27 and 0.33** for Western Area Rural, Bombali and Bo; prior literature **Gignoux 0.33, CDC 0.40, Scarpino 0.83**; "reporting rates increased over the course of the epidemic in all districts". **New detail this run:** by 30 March 2015 Western Area Urban reached "**0.96 (credible interval: {0.93,0.98})**", but "**Bombali and Bo remain[ed] near their initial low values as late as January 2015**" — maturation was strongly **uneven**, and the rural districts lagged for months |
| B7 | Meltzer M.I., Atkins C.Y., Santibanez S., et al., *MMWR Suppl* 2014;63(3):1–14 — <https://www.cdc.gov/mmwr/preview/mmwrhtml/su6303a1.htm> | Re-verified: "A potential underreporting **correction factor of 2.5** also was calculated" → reporting rate 0.40 |
| B8 | Gignoux E., Idowu R., Bawo L., et al., *Emerg Infect Dis* 2015;21(12):2265–2267 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/> | Re-verified: "227 Ebola cases were recorded" (MOHSW) + "99 Ebola cases in the Montserrado County ETUs database", "25 were found in both databases"; Chapman estimate "**876 (95% CI 608–1,143)**" → 227/876 = **0.26** on the MOHSW list alone, 301/876 = **0.34** on the union |
| B8b | Polonsky J.A., Böhning D., Keita M., et al., *Emerg Infect Dis* 2021;27(12):3063–3072 — <https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article> | Re-verified: DRC 2018–2020 Beni, "**913 confirmed and 10 probable** EVD case-patients"; "listed 80,556 contacts, of whom 6,375 were duplicates, resulting in **74,181 contacts to trace**"; contact tracing "identified almost all (n = 792, **99%**) of case-patients with any contacts but only half (n = 207, **48%**) of case-patients with infected contacts". *(913 confirmed again — the 2026-09-01 run's "correction" to 923 stays reverted.)* |
| B9 | Gayedyu-Dennis D., Fallah M.P., Drew C., et al., *J Infect Dis* 2022;227(7):878–887 (PREVAIL, Liberia) — <https://pmc.ncbi.nlm.nih.gov/articles/PMC10319948/> | Re-verified: "Among the **1909 contacts**, 1687 (88%) were uninfected and **222 (12%) were infected**; **115 (6%)** had paucisymptomatic or asymptomatic EBOV infection and **107 (6%) had unrecognized EVD**". A **direction-only** signal |
| B10 | WHO Disease Outbreak News, 16 May 2019 (DRC EVD) — <https://www.who.int/emergencies/disease-outbreak-news/item/16-may-2019-ebola-drc-en> | Re-verified: "Of the total deaths (1147) currently listed in surveillance systems, approximately **two thirds (68%) occurred outside of ETCs**"; "Community deaths denote all EVD (confirmed and probable) cases who died outside of an ETC/TC. This includes cases who die at home, as well as those who die within public/private hospitals and other health centres" |
| B11 | Bower H., Glynn J.R., *Scientific Data* 2017;4:160133 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC5283061/> | Re-verified: "an overall estimate of seroprevalence in asymptomatic people with known case-contact of **3.3% (95% CI 2.4–4.4**, P<0.001)" — asymptomatic infection is **excluded** from the "true cases" target (§7.8) |
| B12 | Worden L., Wannier R., Hoff N.A., et al., *PLOS NTD* 2019;13(8):e0007512 — <https://journals.plos.org/plosntds/article?id=10.1371%2Fjournal.pntd.0007512> | Re-verified: "we estimated the proportion of reported cases (out of all known cases) in DRC to range from a low of **68%** to a high of **96%**" |
| B13 | Warsame A., Eamer G., Kai A., et al., *BMC Medicine* 2023;21:484 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC10696665/> | Re-verified: "A total of **14,624 dispatch alerts** were recorded in the Red Cross SDB database between 6 August 2018 and 10 October 2019"; "**99%** were responded to, **89% within 24 h**"; **61%** of SDBs successful overall vs **90.5%** for confirmed cases; oral-swab collection "**93.6% (11,469/12,260)**" complete for community deaths; "**12.5% (1,754/14,035)**" of alerts involved community and/or family non-acceptance. **New quantitative detail this run:** insecurity events raised the odds of an unsuccessful burial **1.73-fold (95% CI 1.47–2.03)** |

### 1.5 Analysis scripts (this run)

| Script | Purpose |
|---|---|
| `scripts/underreporting_cfr_deconv_2026-09-15.py` | Provenance-aware loading; **new section (0)** comparing what each SitRep-grid scrape *claimed* against what the CSV *carries*, which surfaces the rejected 09-12 `recovered = 7`; **new section (0b)** validating the previous run's anchor against the repository as it stands now; Nishiura (M1) delay-adjusted CFR + convolution LS + joint deaths/recoveries Poisson MLE with a recovery-completeness nuisance + free-delay Poisson back-calculation + expanding-window drift + delay / post-mortem / κ sensitivity + the window-decomposed CFR identity (M4) + death-side resolved-outcome diagnostic; **new section (11)** anchor-choice sensitivity (09-10 vs 09-11 vs 09-12) and **section (12)** a dark-indicator census |
| `scripts/underreporting_mc_2026-09-15.py` | 400 000-draw Monte-Carlo synthesis (seed 20260915); every CFR input recomputed from `data/processed/`; CSV writer; p_bench / p_obs / D4 / route-weight / confirmed-known / known-true **and anchor-choice** sensitivity grid |
| `scripts/underreporting_selfcheck_2026-09-15.py` | **290** automated validity / coherence checks on the output CSV, including a row-for-row schema/ordering comparison against `2026-09-08_full.csv`, re-derivation of both anchors, proof that the anchor row is mirror-carried while 09-11/09-12 are not, and assertion that the Uganda hold really is a hold |

---

## 2. Countries included / excluded

* **DRC — INCLUDED.** Active, ongoing transmission. Confirmed cases rose 6436 → 7022 in the
  seven days to the anchor (**+586 = 83.7/day**) and deaths 3095 → 3398 (**+303 = 43.3/day**).
  Case rates over 7/14/21/28 days are **83.7 / 82.8 / 78.4 / 82.0** per day — still **flat**,
  within 5.3/day, with no monotone ordering. Week-on-week: 73.6 → 86.7 → 92.6 → 69.7 → 81.9 →
  **83.7** cases/day. **Deaths, however, have re-accelerated:** 43.3 (7 d) > 41.0 (14 d) >
  40.0 (21 d), reversing last run's clean death-side deceleration.
* **Uganda — INCLUDED**, with the caveat stated plainly. It is a genuine cross-border
  outbreak, **not** a medevac artefact: of 20 confirmed cases, **15 imported and 5 locally
  acquired** (`numerical_data_uganda_numerical_values.csv`), so autochthonous transmission
  did occur. But transmission is almost certainly **interrupted**: last new confirmed case
  **2026-06-21**, i.e. **37 days** before the Uganda anchor and **86 days** before
  `forecast_date` — more than 2× the 42-day (two-incubation-period) rule — with
  `current_admissions = 0`, `active_contacts_under_follow_up = 0`, 821/831 contacts (98.8%)
  having completed 21-day follow-up, and all 20 outcomes resolved (18 recoveries +
  2 deaths). The estimate therefore applies to Uganda's **cumulative outbreak totals**, not
  to ongoing incidence. No end-of-outbreak declaration appears in the repository, so Uganda
  is retained rather than dropped.
* **Excluded: none.** The repository contains no other country's series — in particular
  **no single-imported / medevac-only case record** — so no country had to be dropped on
  that ground.

---

## 3. Anchor

| Country | anchor_date | Anchor values (reported, **confirmed**) |
|---|---|---|
| **DRC** | **2026-09-10** | **7022 confirmed cases, 3398 confirmed deaths** (also 1671 recovered, **837** suspected cases in isolation) — all four from the authoritative GitHub mirror, **no re-identification of any kind** |
| **Uganda** | **2026-07-28** | **20 confirmed cases, 2 confirmed deaths** (also 18 recoveries; 0 admissions; 0 active contacts; **3525 persons tested**; 604 alerts / 594 verified; 831 contacts listed / 821 completed; 5465 travellers screened; 15 imported / 5 local) — MoH dashboard |

**Why 2026-09-10 for DRC and not 2026-09-12.** Three reasons, in order of weight:

1. **Provenance.** `metadata['github']['files'][*]['latest_date']` is **2026-09-10** for all
   four indicators used (7022 / 3398 / 1671 / 837). 09-11 and 09-12 exist only as HTML
   SitRep-grid scrapes, and the 09-12 scrape emitted a value (`recovered = 7`) that is
   absurd against a series at 1671 — one bad value out of three on that row (§1.2).
2. **Signal availability.** Two of the six signals combined below — the outcome-resolved
   share (the κ / completeness leg of §4.3) and the isolation-census funnel ratio (§4.4) —
   are simply **undefined** on 09-11 and 09-12, because neither the recovered column nor the
   isolation census is published there.
3. **It costs nothing.** `p_obs` = **0.5066** at 09-10 vs **0.5051** at 09-12 (Δ = −0.0015,
   against a logit sd of 0.204), and combined DRC ρ_c = **0.597** vs **0.599**. Reported in
   the script so the choice can be audited rather than trusted.

The 09-11/09-12 values are still *used*, as a forward consistency check: they continue both
series smoothly and their labels pass the independent admissibility test. They are simply not
what the published anchor is pinned to. The DRC anchor is **5 days** before `forecast_date`;
Uganda's is 49 days before.

---

## 4. DRC

### 4.1 Signal D1 — delay-adjusted CFR vs the BDBV benchmark (→ **cases**)

The reported crude CFR (0.4839) is biased **down** because only 72.2% of confirmed cases have
a recorded outcome; the naive resolved CFR (0.6703) is biased **up** because deaths resolve
faster than discharges. I deconvolved the repository's own daily series against the B1 delay
pmfs discretised as gammas:

| Estimator | Adjusted CFR among **ascertained** cases |
|---|---|
| Nishiura (M1), deaths-only, B1 central delays (u_T = **0.9551**) | **0.5066** |
| Joint deaths+recoveries Poisson MLE at κ̂ = **0.556** | **0.5066** |
| Poisson back-calculation, delay **estimated from the data**, full series | 0.520 |
| … mature series (from 2026-06-13) | 0.528 |
| … last 12 weeks (from 2026-07-10) — *identified*, sd 5.01 d | 0.531 |
| … last 9 weeks (from 2026-07-31) — *identified*, mean 2.67 d / sd 4.70 d | 0.528 |
| … last 7 weeks (from 2026-08-14) — *identified*, mean 1.98 d / sd 2.47 d | 0.517 |
| … last 5 weeks (from 2026-08-28) — *identified* | 0.511 |
| … last 4 weeks (from 2026-09-04) — *identified* | 0.519 |
| … same joint MLE with κ fixed at 0.4 / 0.5 / 0.6 / 0.8 / 1.0 | 0.461 / 0.490 / 0.520 / 0.582 / 0.643 |
| Convolution LS, deaths only | 0.555 |
| Joint LS, no κ nuisance | 0.633 |
| Nishiura, faster confirm→outcome (2.5/4.0 d) | 0.497 |
| Nishiura, longer onset-basis delays (7.5/6.8 d) | 0.528 |
| Nishiura, slow delays (9.0/5.0 d) | 0.538 |
| Post-mortem-confirmation mixture (φ = 0.2 / 0.35 / 0.5) | 0.502 / 0.498 / 0.495 |

Four diagnostics matter this run.

1. **The expanding-window cCFR plateau now runs to nine weekly readings:**
   0.4263 (07-15) → **0.5077 (07-22)** → 0.4886 → 0.4932 → 0.5042 → 0.5079 → 0.5066 →
   0.5084 → 0.5056 (09-09) → **0.5066 (09-10, anchor)**. The band across all nine is
   0.4886–0.5084; **the last six sit inside 0.0042 of each other and the last five inside
   0.0028**. This remains the most stable input in the model.
2. **Last run's headline did not persist — and this is the calibration lesson of the week.**
   The 2026-09-08 run reported that the 7-day incremental CFR had fallen to 0.469, *below*
   the cumulative crude for the first time, and built a three-way directional ambiguity
   around it. It has **rebounded to 0.517**, back above the crude (0.4839) and level with the
   21- and 28-day windows (**0.511**, **0.516**). The 14-day value is 0.495. The dip was
   one-week noise, not a change in ascertainment or in true severity. The correct response is
   to *drop* the ambiguity rather than to keep carrying it — which is what §4.4 does.
3. **The free-delay back-calculation is now identified on five of seven windows** (12 w, 9 w,
   7 w, 5 w, 4 w; delay sds 5.01 / 4.70 / 2.47 / 0.50 / 1.31 d), up from two last run. Only
   the full and "mature" windows still peg the 30-day sd bound, which reflects a long backfill
   tail rather than a clinical delay. The θ range is **0.511–0.531**, tighter and more
   centrally placed than last run's 0.503–0.529.
4. **Both completeness diagnostics rose again and continue to agree.** The outcome-resolved
   share went 0.7152 → **0.7219** (sixth consecutive rise) and κ̂ went 0.548 → **0.556**
   (second consecutive rise). Deaths as a share of resolved outcomes fell 0.6722 → **0.6703**.

The nowcast target is the **cumulative** undercount, so the cumulative-ledger cCFR (0.5066)
is the right centre; window-level variation is handled by the decomposition in §4.2.

→ **p_obs (delay-adjusted CFR among ascertained cases) = 0.5066 cumulative, with a
logit-normal sd of 0.204** (90% ≈ 0.423–0.589). The sd is **tightened** from 0.208 because
the plateau is a reading longer, the back-calculation is identified on five windows instead
of two with a narrower θ range, the two completeness diagnostics rose together again, and
last run's three-way directional ambiguity (diagnostic 2) has resolved. The interval still
covers the post-mortem-mixture floor (0.495), the fast-delay case (0.497), the
back-calculations (0.511–0.531), the slow-delay ceiling (0.538) and the κ = 0.5–0.6 band.

**Benchmark p_bench** — the CFR that would be observed under complete ascertainment.
**Applied benchmark: HELD at Beta(mean 0.390, sd 0.068)** (90% ≈ 0.281–0.502). Every
constituent was re-fetched this run and **none of them moved**:

> **Case-weighted pool of the two primary BDBV investigations** (the primary estimator):
> Uganda 2007 (B3a) 39/116 = 0.336 and DRC 2012 Isiro (B3c) 34/62 = 0.548, pooled
> **(39+34)/(116+62) = 73/178 = 0.410**.
> **Species-specific meta-analytic pools**: Izudi & Bajunirwe 2024 (B3d) "Bundibugyo virus
> (CFR=**32.8%**, 95% CI 25.8–40.2)"; Nyakarahuka et al. 2016 (B3e) "*Bundibugyo ebolavirus*
> … **34%**".
> **Confirmed-only cross-check** (B3b): 17/43 = **0.395** among acute-confirmed Uganda-2007
> BDBV cases — reassuringly close to the applied 0.390.
> **Range check** (B2): CEPI "between 30 percent and 50 percent".

A per-case probability is properly estimated by **case-weighting** (0.410), not by pooling
outbreak-level proportions (~0.33), so the case-weighted figure stays the primary estimator —
but two independently published pooled estimates at 0.328 and 0.34 are real downward pressure,
and *every* one of these figures is a CFR among **ascertained** cases in ledgers that were
themselves incomplete and whose probable class was fatal-community-dominated (B3c: probable
community CFR **93.8%**), which biases them all **up** as estimates of the CFR under
*complete* ascertainment. Last run moved p_bench 0.400 → 0.390 on two newly-found
meta-analyses; **this run there is no new evidence, so it is held.** Moving a benchmark in the
absence of new evidence would be fitting to noise.

**Arithmetic.** With ρ the reporting rate, p_obs = (ρ_d/ρ_c)·p_true, so

> **ρ_c = ρ_d × p_bench / p_obs = ρ_d × 0.390/0.5066 = 0.7699 · ρ_d = 0.7699 × 0.764 = 0.588.**

This is the M2 (Russell) identity generalised to imperfect death ascertainment. The
**29.9%** CFR excess over benchmark (0.5066/0.390 = 1.299) is the direct arithmetic signature
of missing **milder** cases: a missed mild case removes a survivor from the denominator only,
inflating the apparent CFR.
→ **D1 ρ_c (full Monte-Carlo, median of the ratio) = 0.577, 50% [0.490, 0.675],
90% [0.379, 0.833].**

### 4.2 Signal D1b — the same identity applied per 4-week window (→ **cases**)

Applying one cumulative cCFR to a 17-week ledger assumes ascertainment was constant over
those 17 weeks. B6 measured the opposite. So the identity is applied window by window
(method M4) and recombined as a **true-case-weighted harmonic mean**, which is what
"reported ÷ true" means for a cumulative total:

| window | ΔC | ΔD | raw ΔD/ΔC | **p_obs,w** (delay-adjusted) | ρ_c,w/ρ_d at p_bench 0.390 |
|---|---|---|---|---|---|
| 2026-05-22 … 06-18 | 850 | 236 | 0.278 | **0.3107** | 1.000 (clipped) |
| 2026-06-19 … 07-16 | 1262 | 616 | 0.488 | **0.5170** | 0.754 |
| 2026-07-17 … 08-13 | 2532 | 1354 | 0.535 | **0.5618** | 0.694 |
| 2026-08-14 … 09-10 | 2295 | 1184 | 0.516 | **0.5153** | 0.757 |

Recombined: **6939 / (850/1.000 + 1262/0.7544 + 2532/0.6943 + 2295/0.7569) = 0.7540**,
against the cumulative form 0.390/0.5066 = **0.7699** — i.e. the window decomposition implies
an *effective* cumulative p_obs of 0.390/0.7540 = **0.5173** rather than 0.5066, a
**2.1% downward** correction to ρ_c (was 1.9% last run). The mechanism: the badly-ascertained
middle windows carry more true cases than the cumulative average implies, and harmonic
weighting gives them their proper weight.

The profile now reads: the CFR excess **built up** through July (0.311 → 0.517 → 0.562) and
has **flattened**, not reversed (0.515 in the most recent window). Last run's reading that it
"has started to ease" is downgraded to "has stopped rising", consistent with the incremental
CFR rebound in §4.1.

→ **D1b ρ_c = 0.576, 50% [0.489, 0.668], 90% [0.379, 0.807].** In the Monte Carlo, D1 and
D1b share the same delay/model shock draw-by-draw, so they are coherent rather than two
independent guesses. **Honest caveat, unchanged: this route barely moves the answer.** The
weight sensitivity in §4.6 shows ρ_c = 0.598 at zero weight on D1b and 0.596 at full weight,
because the first window's ρ_c,w clips at 1.0 (its p_obs,w of 0.311 is *below* p_bench) and
that clip offsets the harmonic penalty. Its value is as a **robustness check that the
cumulative-cCFR form is not materially biased by ascertainment drift**, not as a lever.

### 4.3 Signal D2 — community deaths, unsafe burials, confirmed-only ledger (→ **deaths**)

ρ_d is built as (confirmed ÷ known deaths) × (known ÷ true deaths). **This is exactly the
Gibbons surveillance pyramid (M5), newly cited this run**: *known/true* is the
**under-ascertainment** leg (a death that never reaches any part of the system, i.e. never
"attends healthcare services"), and *confirmed/known* is the **underreporting** leg (a death
the system knows about but which is never swabbed and so never enters the confirmed column).
Gibbons also makes explicit that `underreporting_factor` in the CSV **is** the multiplication
factor, "MF = 100/(percentage reported)".

* **confirmed/known — Beta(mean 0.878, sd 0.066)**, nudged up from 0.876.
  The reported column is `national_cumulative_confirmed_deaths`, and by B5 one of DRC's four
  probable-case criteria is precisely "Suspected case in a person who is dead and has an
  epidemiologic link to Ebola", so unswabbed community deaths are excluded by construction.
  Empirical anchors:

  | Anchor | Value | Basis |
  |---|---|---|
  | DRC 2018-20, modern & mature (B4 + B5) | **> 0.931** | at most 158 probable among 2299 deaths — and, since DRC's probable class also contains *living* epi-linked suspects and "clinician suspects Ebola", strictly fewer than 158 of those deaths were probable, so 0.931 is a **strict** lower bound |
  | DRC 2018-19 SDB swabbing (B13) | **0.936** | oral-swab collection 93.6% (11,469/12,260) complete for community deaths; 99% of 14,624 dispatch alerts responded to |
  | Uganda 2007 BDBV (B3a+B3b) | **0.436** | 17 deaths among the 43 acute-confirmed, over 39 confirmed+probable deaths |
  | DRC 2012 Isiro BDBV (B3c) | **0.382** | ETC-confirmed 9/18 died + community-confirmed 4/18 died = 13, over 34 total fatalities |

  **Why the nudge is +0.002 and not last week's +0.004.** In favour: the outcome-resolved
  share rose for a **sixth** consecutive week (0.7152 → 0.7219); κ̂ rose a **second**
  consecutive run (0.548 → 0.556); D/(D+R) fell again (0.6722 → 0.6703); the B4 bound is now
  known to be strict (B5); and the ingest pipeline demonstrated a **working admissibility
  filter on live data** by rejecting the 09-12 `recovered = 7` (§1.2). Against: the
  death-confirmation **load rose 12% this week** — 38.7 → **43.3 deaths/day**, the highest
  7-day death rate since mid-August — and the sixth repetition of the same favourable
  indicator carries less marginal information than the first. A weekly ratchet that only ever
  goes up is a modelling failure mode, so the nudge is deliberately halved.
  Held far **below** the 0.93 modern anchor because the 2026 confirmed-death load is ~**13×**
  the 2018-20 daily average (2299 deaths / 694 days = 3.3/day vs 43.3/day here), the zone is
  insecure / M23-affected — B13 measures insecurity events at an odds ratio of **1.73
  (95% CI 1.47–2.03)** for burial failure — only 61% of SDBs met the full "successful"
  definition, 12.5% of alerts met community or family non-acceptance, and the ledger is
  confirmed-only. sd held at 0.066.
* **known/true — Beta(mean 0.862, sd 0.075)**, nudged up from 0.860.
  Deaths that never generate any alert at all: concealed or unsafe burials, distrust-driven
  avoidance, deaths in insecure/M23-affected zones. B10 shows **68%** of DRC EVD deaths occur
  outside ETCs, i.e. exactly where an alert is optional; B3c shows community BDBV deaths
  escaping testing carry a **93.8%** CFR, so they are real deaths rather than
  misclassification. The small upward shade reflects an alert net that is now not merely
  broad but **steady**: the isolation census sat inside **813–851 on every one of the seven
  days to the anchor** (738–869 over ten days, the wider range being the 09-02/09-03 dip)
  while confirmations ran at 83.7/day, and the funnel ratio held **9.60–10.00 d** over the
  five days to the anchor. A census that neither spikes nor collapses while throughput is
  high is an alert pipeline in equilibrium rather than one shedding suspects.
  There is still **no in-repo measurement** of this quantity, so sd stays deliberately wide
  at 0.075.
* Product (mean ≈ 0.7568) plus a logit-scale structural shock **(sd 0.100 → 0.098)** →
  **ρ_d = 0.764, 50% [0.700, 0.821], 90% [0.596, 0.888].**

### 4.4 Signal D3 — funnel pressure, testing backlog, harmonisation batches, contact-tracing gaps (widens both)

**Two of last run's open ambiguities closed this week, and one new adverse signal opened.**

*Closed (i): the confirmation funnel is not merely easing, it is stable.* Expressing the
suspect-isolation census in days of confirmations (census ÷ 7-day confirmed-case rate):

| date | isolation census | 7-day confirmation rate | census in days of confirmations |
|---|---|---|---|
| **2026-08-28** | **896** (series high) | **69.6/d** | **12.88 d** ← peak |
| 2026-09-05 (last anchor) | 851 | 80.4/d | 10.58 d |
| 2026-09-06 | 819 | 83.7/d | 9.78 d |
| 2026-09-07 | 813 | 81.6/d | 9.97 d |
| 2026-09-08 | 833 | 84.7/d | 9.83 d |
| 2026-09-09 | 823 | 85.7/d | 9.60 d |
| **2026-09-10** (anchor) | **837** | **83.7/d** | **10.00 d** |

The ratio has held in a 0.40-day band for five consecutive days at a confirmation rate 20%
above the late-August trough. The late-August spike was a **throughput backlog that drained**,
and the system is now running at equilibrium.

*Closed (ii): the three-way CFR-decline ambiguity.* Last run's dominant new uncertainty was
why the 7-day incremental CFR had fallen to 0.469 — better case ascertainment (helps ρ_c), a
genuinely falling true CFR (would mean p_bench should be lower, hurting ρ_c), or deteriorating
death ascertainment (hurts ρ_d). It **rebounded to 0.517**, level with the 21- and 28-day
windows. None of the three readings needs to be carried, and none of them is banked.

*Newly open, and the reason the widening is only −0.002:* **re-fetching B6 surfaced the
district-level detail the headline conceals.** Dalziel's reporting rates did rise "in all
districts", but only the **capital** reached 0.96 (CI 0.93–0.98) by 30 March 2015, while
"Bombali and Bo remain[ed] near their initial low values as late as January 2015" — i.e. near
**0.27–0.33** for five months. Maturation was strongly **uneven**, and the districts that
lagged were the rural ones. DRC 2026's affected zone is exactly that kind of setting, and a
**national aggregate cannot see the lag**: a national ρ_c of 0.60 is equally consistent with
uniform 0.60 everywhere and with 0.85 in the well-served zones against 0.35 in the insecure
ones. This is now the single most important thing the in-repo data cannot resolve.

Other D3 components:

* **The entire left-hand side of the funnel is dark.**
  `national_suspected_cases_under_investigation` has not been published for **42 days** (last
  value 13 393 on 2026-08-04, ≈3.37 pending investigations per confirmed case);
  `national_cumulative_suspected_cases` for **42 days**; `national_cumulative_suspected_deaths`
  for **66 days**. These are the indicators that would settle both the district-heterogeneity
  question and the alert-generation denominator, and they are exactly the ones not being
  published.
* **Contact-follow-up gap (B8b).** The best DRC-specific measurement of this mechanism is a
  unilist capture–recapture on 2018–2020 (Polonsky et al., 913 confirmed + 10 probable cases,
  74 181 contacts to trace): contact tracing detected **99%** of case-patients with any
  contacts but only **48%** (207 of an estimated 434) of case-patients whose contacts became
  infected. Even in an outbreak whose overall ascertainment was good, the contact-tracing arm
  alone missed roughly half of the transmission-relevant cases. At ~84 confirmed cases/day
  the load per tracer is far higher here, which bounds how much credit that arm can be given
  and is a key reason ρ_c's 90% interval extends down to 0.42.
* **No capture–recapture and no transmission-chain estimator is possible on the 2026 data.**
  The repository holds only aggregate national time series — no line list, no second
  overlapping case list, no case-investigation records naming infectors. The Chapman/unilist
  estimators of B8/B8b cannot be applied to this outbreak directly, and neither can the
  Jarvis et al. estimator (M3), whose input is the proportion of investigated cases with a
  known reported infector and whose published results are simulation-only. All three enter as
  external priors on the analogue route (D4). Stated so the method is not over-claimed.
* **The 2026-07-21 → 07-22 step** — cases 2536 → 2905 (+369, **+14.6%**) with deaths
  1033 → 1269 (+236, **+22.8%**), an implied **batch CFR of 0.640** — was a retrospective
  harmonisation of a death-heavy tranche. Most of that is *backfill* (out of scope here), but
  a batch that death-heavy is direct evidence that community deaths enter the ledger late,
  and that some never enter at all. It is still visible as the 07-22 spike to cCFR 0.5077 and
  as the third window's p_obs,w of 0.5618 in §4.2.
* **Gibbons (M5) on uncertainty**, verified verbatim: "even small degrees of uncertainty in
  measuring individual components of UE can lead to wide ranges in incidence estimates", and
  a warning that point-estimate multipliers reported without uncertainty "give a false
  impression that we are sure that these point estimates are correct". That is the
  methodological licence for the deliberately wide 90% bands here.
* B1's own verified mechanism statement — symptomatic persons "evading diagnosis and
  treatment", laboratory diagnoses "not … included in national databases", and suspected EVD
  cases "buried without a diagnosis having been made" — is the qualitative three-channel
  description of exactly what D3 is widening for.

### 4.5 Signal D4 — analogue prior on EVD case reporting rate (→ **cases**)

Independent of the CFR route. Anchors: B8 capture–recapture **0.26** on the MOHSW list alone
(0.34 on the union of both lists; cited as 0.33 by B6); B7 CDC **0.40**; B6 districts
0.27–0.68 in Oct-2014; Scarpino 0.83; B12's DRC-specific **0.68–0.96** for North Kivu
2018-19; and B9's finding of unrecognised symptomatic EVD equal to 6% of a followed
household-contact cohort as a floor-side reminder that even intensive follow-up misses cases.

DRC 2026 is adjusted **upward** from the West-Africa early-epidemic mass (standing INRB/INSP
EVD surveillance and laboratory architecture, daily national SitReps, a large visible alert
pipeline) but **downward** from B12's DRC-2018-19 range, because the 2026 case load is
~**17×** the 2018-20 daily average (3481 cases / 694 days = 5.0/day vs 83.7/day here) and the
zone is insecure.

**HELD at 0.608 (sd 0.133) for a third run** — and this run the two sides genuinely cancel:

* *Upward:* response maturity independent of trajectory — 17 weeks of ledger, a sixth consecutive
  week of rising outcome resolution, κ̂ up again, and an ingest pipeline that demonstrably
  filters bad values.
* *Downward, and new:* B6's district detail (§4.4) shows maturation was strongly uneven and
  the rural, insecure districts lagged near 0.27–0.33 for months. The DRC 2026 affected zone
  is that kind of setting.
* *Neutral-to-downward:* the epidemic is still **not declining** (83.7 / 82.8 / 78.4 / 82.0
  cases/day over 7/14/21/28 d; week-on-week 81.9 → 83.7), so B6's maturation premise — which
  the 2026-09-01 run wrongly banked and the 2026-09-08 run correctly un-banked — is still
  not met.

→ **ρ_c^D4 ~ Beta(mean 0.608, sd 0.133)** → **0.614, 50% [0.517, 0.705], 90% [0.379, 0.817]**.

### 4.6 Combination (DRC)

400 000 Monte-Carlo draws, seed 20260915. ρ_d as in §4.3. For cases, the three routes were
averaged on the logit scale with weights **0.36 (D1, cumulative CFR identity) / 0.24 (D1b,
window-decomposed) / 0.40 (D4, analogue prior)** — i.e. the outbreak-specific CFR route keeps
its total weight of 0.60, split 60/40 between the cumulative and window forms — plus a
logit-normal structural shock (sd **0.178**, from 0.180) for benchmark / delay-pmf / model
choice and the D3 widening; clipped at ≤ 0.97.

| Signal | median | 50% | 90% |
|---|---|---|---|
| p_obs cumulative (M1) | 0.507 | 0.472 – 0.541 | 0.423 – 0.589 |
| p_bench (BDBV, complete ascertainment) | 0.388 | 0.343 – 0.436 | 0.281 – 0.504 |
| D1 CFR-ratio ρ_c | 0.577 | 0.490 – 0.675 | 0.379 – 0.833 |
| D1b window-decomposed ρ_c | 0.576 | 0.489 – 0.668 | 0.379 – 0.807 |
| D4 analogue ρ_c | 0.614 | 0.517 – 0.705 | 0.379 – 0.817 |
| **Combined ρ_c** | **0.597** | **0.523 – 0.671** | **0.422 – 0.782** |
| **ρ_d** | **0.764** | **0.700 – 0.821** | **0.596 – 0.888** |

**Non-circular cross-check.** Inverting the CFR identity through the *analogue* prior gives an
independent read on deaths: ρ_d = ρ_c^D4 × p_obs/p_bench → median **0.790**, against the D2
mechanistic build of **0.764**. Two routes built from disjoint evidence (D2 from probable-death
shares, the SDB swabbing rate and community-death benchmarks; D4 from external reporting-rate
studies propagated through this outbreak's own CFR) agree to within **0.026** — identical to
last run's gap, and well inside ρ_d's 50% interval. ρ_d in the CSV comes from **D2 alone**, so
the primary path is not circular.

**Sensitivity (from `underreporting_mc_2026-09-15.py`):**

| Lever | Values → combined DRC ρ_c |
|---|---|
| p_bench | 0.300 → **0.517**; 0.328 (B3d) → **0.543**; 0.350 → **0.563**; **0.390 → 0.599**; 0.410 (case-weighted pool) → **0.617**; 0.450 → **0.654**; 0.500 → **0.702** |
| p_obs | 0.460 → **0.642**; 0.4839 (crude) → **0.618**; **0.5066 → 0.597**; 0.530 → **0.565**; 0.560 → **0.539** |
| D4 mean | 0.500 → **0.551**; 0.550 → **0.571**; **0.608 → 0.597**; 0.650 → **0.616**; 0.700 → **0.640** |
| D1 vs D1b weight (total 0.60) | 0.60/0.00 → **0.598**; 0.48/0.12 → **0.597**; **0.36/0.24 → 0.597**; 0.24/0.36 → **0.596**; 0.00/0.60 → **0.596** |
| **anchor choice** | 09-10 mirror (p_obs 0.5066) → **0.597**; 09-12 provisional (p_obs 0.5051) → **0.599** |
| confirmed/known → ρ_d | 0.820 → **0.712**; **0.878 → 0.764**; 0.930 → **0.813** |
| known/true → ρ_d | 0.800 → **0.707**; **0.862 → 0.764**; 0.910 → **0.810** |

**Implied corrected totals (context only, not an output):** true cases ≈ **11 769**
(90% 8 979–16 633) vs 7022 reported; true deaths ≈ **4 446** (90% 3 827–5 698) vs 3398
reported — i.e. roughly **4 750 unascertained cases and 1 050 unascertained deaths**. Implied
*true* crude CFR ≈ **0.383** (median of the ratio; 0.378 from the ratio of rounded medians)
against a reported crude 0.4839 — and 0.383 × (0.5066/0.4839) = **0.401**, close to p_bench
0.390. The residual 0.011 gap is expected: the combined ρ_c blends the D1/D1b routes (weight
0.60) with the D4 analogue prior (0.40), and a median of ratios is not the ratio of medians.

---

## 5. Uganda

**Deliberately HELD, unchanged, at the previous run's parameterisation for the fourth week.**
The Uganda inputs are **byte-identical** to the last three runs:
`numerical_data_uganda_cases.csv` and `numerical_data_uganda_numerical_values.csv` are
unchanged, and the only change anywhere in the Uganda folder is the metadata string
`dashboard_updated_relative`, "Updated 42 days ago" → "Updated 49 days ago".
**Elapsed time is not evidence about this quantity.** The target is a *permanent,
May–June-phase* undercount — mild cases that never presented while transmission was live — of
a ledger frozen at the 2026-07-28 anchor. Seven more days of a stale dashboard neither adds
nor removes any of those cases. Both the mean and the sd are therefore held; the weekly
elapsed-time ratchet the 2026-08-18 run correctly stopped is not restarted.

The printed medians differ from last week's file by at most **0.001** in two places
(cases `lo50` 0.834 → 0.833; deaths `median` 0.921 → 0.922). That is **Monte-Carlo noise from
the new seed** (20260908 → 20260915), not a revision — the parameters are identical, and the
self-check asserts the difference is within one unit in the last printed place.

### 5.1 Cases

* **The CFR route points the opposite way and is therefore not used as a multiplier.** All 20
  confirmed cases have resolved outcomes (18 recoveries + 2 deaths), so no delay adjustment is
  needed: **p_obs = 2/20 = 0.100** (Clopper–Pearson 95% CI **0.012–0.317**). Against
  p_bench = 0.390 the ratio p_bench/p_obs = 3.9, and it stays above 1 even at the upper CI
  bound (0.390/0.317 = **1.23**). Uganda's CFR is also far below the 40% among acute-confirmed
  BDBV cases in Uganda 2007 (B3b, re-verified: "Of the 43 cases confirmed from acute-phase
  samples, 17 deaths occurred, for a proportion of 40%"), the 33.6% for the whole 2007
  outbreak (B3a) and the 32.8% species pooled estimate (B3d). The CFR identity therefore
  provides **no evidence of case under-ascertainment** — it indicates Uganda captured mild
  cases and/or treated early — and is used as a qualitative upward signal only.
* **Surveillance-performance signals (all in-repo):** 594/604 alerts verified (**98.3%**);
  821/831 contacts completed 21-day follow-up (**98.8%**); 0 active contacts; 0 current
  admissions; **3525 persons tested = 176 per confirmed case**; 5465 travellers screened;
  15 imported / 5 locally acquired.
* **Offsetting negatives.** (i) The dashboard has now been static for **49 days**, so "no new
  cases" and "no new updates" remain observationally indistinguishable. (ii) DRC-side
  importation pressure remains material — ~84 confirmed cases/day across a border with 2105
  recorded inbound travellers — into a country where 15 of 20 cases were imported from a
  setting whose own case ascertainment is ~0.60. (Note this bears on *future* risk, not on the
  ascertainment of the 2026-07-28 ledger.)
* **Residual risk:** mild or self-resolving cases that never presented would not show up in any
  of these metrics; B9 found unrecognised symptomatic EVD in a well-followed household-contact
  cohort.
* → **ρ_c ~ Beta(mean 0.880, sd 0.087)** → **median 0.899, 50% [0.833, 0.946],
  90% [0.709, 0.984]**. Deliberately **not** 1.0: near-perfect metrics constrain but do not
  prove complete ascertainment, and a dashboard frozen for seven weeks is not the same as an
  actively confirmed zero.

### 5.2 Deaths

Death ascertainment *among known cases* is complete (all 20 outcomes recorded). Missed deaths
can therefore only come from entirely missed cases, and those are selected towards mild illness
— a fatal VHF in a district under declared-outbreak surveillance is very likely to generate one
of the 604 alerts. Modelled explicitly:

```
missed_cases  = 20 × (1/ρ_c − 1)
CFR among missed cases                         ~ Beta(mean 0.20, sd 0.08)   # below the BDBV benchmark: fatal cases alert
P(missed case's death still found post mortem) ~ Beta(mean 0.55, sd 0.15)
missed_deaths = missed_cases × CFR_missed × (1 − P_found)
ρ_d           = 2 / (2 + missed_deaths)
```

→ **ρ_d median 0.922, 50% [0.853, 0.963], 90% [0.702, 0.990]**. The median sits **above** the
case rate but with a **fatter left tail**: with only 2 reported deaths, a single missed death
drops ρ_d to 0.67, which is what the 90% lower bound encodes.

**Implied corrected totals (context only):** true cases ≈ **22.2** (90% 20.3–28.2) vs 20
reported; true deaths ≈ **2.2** (90% 2.0–2.8) vs 2 reported.

---

## 6. Why cases and deaths differ, and why the countries differ

* **Deaths are better ascertained than cases in both countries** (DRC 0.764 vs 0.597; Uganda
  0.922 vs 0.899). A death is a salient, alert-generating, burial-team-visible event actively
  sought by post-mortem swabbing — B13 measures that swabbing at **93.6%** completion in a
  mature DRC response — whereas a mild or atypical case that recovers at home never enters the
  system (B9). The elevated delay-adjusted CFR in DRC (0.5066 against a 0.390 benchmark) **is**
  the arithmetic footprint of that asymmetry: the D1 identity forces
  ρ_d/ρ_c = p_obs/p_bench = 0.5066/0.390 = **1.299**, which is not an assumption but a
  measurement from this outbreak's own ledger. The *realised* median ratio in the CSV is
  slightly smaller, 0.764/0.597 = **1.280**, because the combined ρ_c blends the CFR routes
  (total weight 0.60) with the D4 analogue prior (0.40) and a structural shock, and a median of
  ratios is not the ratio of medians. In Gibbons' (M5) terms the two metrics fail at different
  levels of the surveillance pyramid: cases are lost mainly to **under-ascertainment**
  (non-presentation — mild illness, distrust, access, insecure zones), deaths mainly to
  **underreporting** (the system knows of the death but never swabs it — community death,
  burial before sampling, the confirmed-only ledger definition of B5).
* **DRC is far worse ascertained than Uganda** on both metrics: ~84 confirmed cases/day into a
  system with ~3.4 pending investigations per confirmed case and a suspect-isolation census
  worth 10.0 days of confirmations, ~68% of EVD deaths occurring outside ETCs, unsafe burials,
  insecure/M23-affected zones (B13's insecurity OR 1.73 for burial failure), a confirmed-only
  death ledger that structurally omits unswabbed deaths, a contact-tracing arm that even in a
  better-resourced DRC outbreak found only ~48% of transmission-relevant cases (B8b), and
  visible harmonisation batches. Uganda has 20 cumulative cases, 176 tests per case, 98%+ alert
  verification and contact follow-up, and no case for 86 days.
* **Uganda's death gap is narrower than its case gap at the median but wider in the tail**,
  driven purely by small-number granularity (2 deaths).
* **DRC's case interval is much wider than its death interval** (90% width 0.360 vs 0.292),
  because the case estimate carries the p_bench and delay-pmf uncertainty on top of everything
  the death estimate carries.

---

## 7. Main uncertainties

1. **p_bench (BDBV expected CFR) remains the single most influential assumption** for DRC
   cases. Applied benchmark: **Beta(0.390, sd 0.068)**, built from the case-weighted pool of
   the two primary BDBV investigations (**73/178 = 41.0%**; B3a 39/116 = 33.6%, B3c
   34/62 = 54.8%), shaded down towards the two species-specific meta-analytic pools
   (**B3d 32.8%, 95% CI 25.8–40.2**; **B3e 34%**), cross-checked against B3b's confirmed-only
   17/43 = 39.5%, and spanning CEPI's 0.30–0.50 (B2). The whole range moves ρ_c from 0.517
   (p_bench 0.30) to 0.702 (0.50) — roughly −0.08/+0.11 around the central 0.597, the D4
   analogue prior damping the swing. Direction of residual bias: every one of these benchmarks
   is a CFR among *ascertained* cases in an incomplete ledger whose probable class was
   fatal-community-dominated, so all of them lean **high** as estimates of the
   complete-ascertainment CFR, and the true DRC ρ_c could be **lower** than estimated here.
2. **Between-district heterogeneity is now the largest thing the data cannot resolve, and it
   is newly quantified (§4.4).** B6 rose "in all districts" only in the headline; in fact only
   the capital reached 0.96 by March 2015 while "Bombali and Bo remain[ed] near their initial
   low values as late as January 2015" (≈0.27–0.33). A national ρ_c of 0.60 is equally
   consistent with a uniform 0.60 and with 0.85/0.35 across served and insecure zones, and the
   repository holds no sub-national breakdown at all. This is carried in the structural shock,
   not resolved.
3. **Last run's dominant uncertainty resolved as noise, which is itself a calibration
   warning.** The 2026-09-08 run built a three-way directional ambiguity around a 7-day
   incremental CFR of 0.469; it rebounded to 0.517, level with the 21- and 28-day windows.
   For the second week running a one-week movement in a 7-day statistic has been over-read.
   The lesson applied here: window statistics on ≲600 cases are noisy, and nothing in this run
   is moved on a single week's reading.
4. **The epidemic is still not declining, and the deaths side re-accelerated.** Case rates are
   flat (83.7 / 82.8 / 78.4 / 82.0 per day over 7/14/21/28 days) and the 7-day death rate rose
   38.7 → 43.3/day, reversing last run's clean death-side deceleration. B6's
   maturation-in-decline premise is still not met, which is why D4 is held rather than nudged.
5. **Delay pmfs are Zaire-ebolavirus, West-Africa 2014 parameters (B1)** applied to a
   report-date (not onset-date) series for a different species in a different health system.
   The free-delay back-calculation is now identified on five of seven windows (delay sds
   5.01 / 4.70 / 2.47 / 0.50 / 1.31 d) but still pegs the 30-day sd bound on the two longest,
   which is a backfill tail rather than a clinical delay. Sensitivity: p_obs = 0.46 →
   ρ_c **0.642**; 0.5066 → **0.597**; 0.53 → **0.565**; 0.56 → **0.539**.
6. **The known/true death fraction for DRC has no in-repo measurement.** It rests on the
   qualitative two-thirds-community-deaths benchmark (B10), the probable-death shares from
   B4/B3a+b/B3c, and B13's evidence of a broad alert net, with a deliberately wide
   Beta(0.862, 0.075). Sensitivity: known/true = 0.80 → ρ_d **0.707**; 0.862 → **0.764**;
   0.91 → **0.810**. On the *other* leg: confirmed/known = 0.82 → ρ_d **0.712**; 0.878 →
   **0.764**; 0.93 → **0.813**.
7. **B13 is from a different virus, outbreak and scale.** Its 93.6% swab-completion rate is
   measured on community deaths that *reached* the SDB system, in Zaire-ebolavirus North Kivu
   at ~3.3 deaths/day. It says nothing about deaths that never alert, and its own caveats —
   only 61% of SDBs "successful", 12.5% of alerts meeting non-acceptance, and insecurity
   events at an odds ratio of 1.73 (95% CI 1.47–2.03) for burial failure — are why
   confirmed/known is set at 0.878 rather than at the 0.93–0.94 the headline numbers suggest.
8. **Definition of "true cases".** The target is *symptomatic* BDBV disease meeting the case
   definition. Asymptomatic / paucisymptomatic infection (B11: 3.3% seroprevalence in
   symptom-free contacts; B9: 115 of 1909 contacts, 6%) is deliberately excluded; including it
   would push both countries' case reporting rates lower.
9. **Backfill vs permanent undercount are entangled in this ledger.** The 07-22 step (+369
   cases / +236 deaths, batch CFR 0.640), the nine-reading plateau of the expanding-window
   cCFR, the drained isolation backlog, and the third window's p_obs,w of 0.562 all show the
   system integrating death-heavy tranches. The medians may be conservative if a similar
   unintegrated pool exists at the anchor and part of it is never recovered.
10. **The D4 analogue prior mean (0.608) is a judgement call** anchored on studies from other
    outbreaks and other species. Sensitivity: D4 mean 0.50 → combined ρ_c **0.551**; 0.608 →
    **0.597**; 0.70 → **0.640**.
11. **No capture–recapture and no transmission-chain estimator is possible on the 2026 data**
    (§4.4): the repository holds aggregate national series only, with no line list, no second
    overlapping list, and no infector-attribution records. B8, B8b and M3 therefore enter as
    external priors, not as estimators applied to this outbreak.
12. **The window-decomposed route (D1b) is a robustness check, not a lever.** It changes the
    combined median by ≤ 0.002 at any weight from 0 to 0.60 (§4.6), because the first window's
    ρ_c,w clips at 1.0 — its p_obs,w of 0.311 is *below* p_bench, which is itself implausible
    for the earliest phase of an EVD outbreak and more likely reflects deaths lagging fast case
    growth even after delay adjustment.
13. **Uganda's 2-death denominator** makes ρ_d fundamentally discrete; the continuous
    distribution used here smooths it. Uganda's `cfr_missed` (0.20) and `p_found` (0.55) priors
    are assumptions with no in-repo evidence. And **Uganda's dashboard has not advanced its
    as-of date since 2026-07-28**, its own metadata saying it was last updated 49 days before
    the scrape. Interpreted as a genuine plateau (consistent with 0 active contacts, 0
    admissions and all outcomes resolved), but a stalled dashboard would look identical.
14. **Source-verification instability is itself an uncertainty, and it recurred.** Re-fetching
    every benchmark this run produced: B1's CFR CI returned as "68.6 to 72.8" where the prior
    run's fetch returned "69 to 73"; B3a's negative count returned as **77** where the prior
    run "corrected" it to 76 (42+74+77 = 193 ≠ 192, so the *published* breakdown is
    internally inconsistent by one and neither reading is safely "the" number — the prior run's
    confident correction is therefore withdrawn in favour of flagging the inconsistency); and
    B5, re-fetched at table-row level, turned out to have **four** DRC probable-case criteria
    rather than the single dead-and-unswabbed one previously quoted. None changes a median
    materially — the B5 refinement is mildly favourable, in that it makes B4's 0.931 a strict
    lower bound — but it argues for treating any single quoted benchmark digit as provisional.
15. **The DRC anchor is 5 days before `forecast_date` and Uganda's is 49 days before.** These
    are present-state estimates keyed to those anchors, not to 2026-09-15. Two further days of
    DRC data (09-11, 09-12) exist in the repository but sit in the scrape-provenance tier and
    are deliberately not the anchor (§3); using them would move ρ_c by +0.002.

---

## 8. Material revisions vs the 2026-09-08 run

| Quantity | 2026-09-08 | 2026-09-15 | Why |
|---|---|---|---|
| DRC anchor | 2026-09-05 (6604 / 3175 / 1548 / iso 851) | **2026-09-10 (7022 / 3398 / 1671 / iso 837)** | The authoritative mirror advanced 5 days and carries every indicator labelled through 09-10 |
| **Anchor-tier decision** | n/a (no data existed past the mirror) | **The CSV now extends 2 days PAST the mirror (09-11, 09-12, scrape layer). Anchor deliberately stops at 09-10** | The 09-12 scrape emitted `recovered = 7` against a series at 1671 (the pipeline rejected it), and the resolved-share and funnel-ratio signals do not exist on 09-11/09-12. Cost quantified: p_obs 0.5066 vs 0.5051, ρ_c 0.597 vs 0.599 |
| Prior-anchor stability | — | **4 of 4 values at 2026-09-05 still carried unrevised** | New section (0b) of the deconv script |
| DRC incidence read | "Flat: 80.4 / 77.9 / 79.0 / 82.5; week-on-week turned back up" | **Still flat: 83.7 / 82.8 / 78.4 / 82.0; week-on-week 81.9 → 83.7. But DEATHS re-accelerated 38.7 → 43.3/day** | The death-side deceleration last run reported did not persist either |
| **Incremental CFR** | "Fallen to 0.469, below the cumulative crude for the first time" — carried as a three-way directional ambiguity | **Rebounded to 0.517, back above the crude (0.4839) and level with the 21/28-day windows (0.511, 0.516)** | The dip was one-week noise. The ambiguity is dropped, not banked in either direction |
| Confirmation funnel | Eased to 10.58 d from a 12.88 d peak | **Stable at 9.60–10.00 d over the five days to the anchor, census 813–851 over seven days, confirmations 20% above the trough** | Not merely easing — in equilibrium |
| **New method** | M4 (window-decomposed identity) | **M5: Gibbons et al., *BMC Public Health* 2014;14:147 — the surveillance pyramid.** Verbatim definitions of under-ascertainment vs underreporting and "MF = 100/(percentage reported)" | Formalises the two-leg ρ_d product, identifies `underreporting_factor` with Gibbons' MF, and supplies the explicit warning about point-estimate multipliers reported without uncertainty |
| **Source corrections** | B8b = 913; B9 demoted to direction-only; B3a "76 negative"; B5 via a single quoted criterion | **B3a: the correction to 76 is WITHDRAWN — this run's fetch returns 77 and 42+74+77 = 193 ≠ 192, so the published breakdown is inconsistent; flagged rather than "fixed". B5: re-fetched at table-row level — DRC has FOUR probable criteria, including a living-epi-linked one, so B4's 0.931 is a STRICT lower bound. B1 CI returned as 68.6–72.8** | Every benchmark re-fetched; B8b again returns 913 |
| **New verbatim detail** | — | **B13: insecurity events raise the odds of an unsuccessful burial 1.73× (95% CI 1.47–2.03). B6: only the capital reached 0.96 by 30 Mar 2015; "Bombali and Bo remain[ed] near their initial low values as late as January 2015"** | B13 supports the low confirmed/known; B6's district detail is new *adverse* evidence and is why D4 was not nudged up |
| DRC p_obs | 0.5045 (logit sd 0.208) | **0.5066 (logit sd 0.204)** | Nishiura 0.5045 → 0.5066; nine-reading plateau (0.4886–0.5084) with the last six inside 0.0042; back-calc identified on five windows (was two) with θ 0.511–0.531; κ̂ and resolved share rose together again |
| DRC p_bench | 0.400 → 0.390 (sd 0.068) | **held 0.390 (sd 0.068)** | Every constituent re-fetched and none moved. Last run moved it on genuinely new literature; moving it again without new evidence would be fitting to noise |
| DRC ρ_d | 0.761 | **0.764** (+0.003) | confirmed/known 0.876 → **0.878** (+0.002, deliberately half last week's nudge: six favourable indicators but the death-confirmation load rose 12%), known/true 0.860 → **0.862** (alert net now steady, not just broad). Shock narrowed 0.100 → **0.098** |
| DRC ρ_c | 0.597 | **0.597** (unchanged at 3 dp) | Three near-cancelling moves: a higher ρ_d pushes up, a higher p_obs pushes down, a slightly larger window-decomposition penalty (1.9% → 2.1%) pushes down |
| DRC D4 | held 0.608 (sd 0.133) | **held 0.608 (sd 0.133)** | Upward (response maturity) and downward (B6's uneven district maturation) arguments cancel; the epidemic is still not declining |
| D3 case shock sd | 0.180 | **0.178** | Two ambiguities closed (funnel direction, CFR decline); one new adverse signal opened (B6 district heterogeneity), so the narrowing is small |
| Uganda ρ_c, ρ_d | 0.880 → med 0.899; med 0.921 | **held: 0.880 → med 0.899; med 0.922** | Inputs byte-identical for a fourth week; only `dashboard_updated_relative` changed (42 → 49 days). The 0.001 differences are new-seed Monte-Carlo noise, not a revision |

Direction of travel: **DRC's death ascertainment improved slightly and its case ascertainment
is unchanged at three decimal places; Uganda unchanged.** The death undercount factor moved
1.31 → **1.31** (0.761 → 0.764 on the rate) and the case factor stayed at **1.68**. The honest
summary of the week is that *the outbreak data moved very little and the literature moved not
at all*, so the estimate should not move either — and the two genuinely new pieces of
information point in opposite directions: the in-repo completeness indicators are favourable
for a sixth week, while re-reading B6 revealed that the analogue evidence base is weaker
than its headline (maturation was uneven and rural districts lagged for months). A run that
reported a clean improvement this week would have been reporting its own priors.

---

## 9. Self-check

`scripts/underreporting_selfcheck_2026-09-15.py` — **290/290 checks pass** (exit 0):

* header matches the schema exactly and contains **no `horizon` / `days_from_anchor` column**;
  12 rows, 6 per country, 3 per country × metric, 4 per quantity; `forecast_date = 2026-09-15`
  and the correct per-country anchor on every row; no duplicate country × metric × quantity;
  and the header, row **count** and country/metric/quantity **row order** are asserted
  identical to `forecasts/underreporting/2026-09-08_full.csv`;
* `reporting_rate ∈ (0,1]` with no median at 1.0; `underreporting_rate ∈ [0,1)`;
  `underreporting_factor ≥ 1` on every row;
* `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 12 rows;
* cross-quantity coherence for all four country × metric pairs: `underreporting_rate = 1 −
  reporting_rate` to ≤ 5e-4 and `underreporting_factor = 1/reporting_rate` to ≤ 5e-3, **with
  the tails flipped** (lo50 ↔ hi50, lo90 ↔ hi90);
* rates printed to exactly 3 dp and factors to exactly 2 dp;
* substantive orderings: deaths better ascertained than cases within each country; DRC worse
  than Uganda on both metrics; DRC's case 90% interval genuinely wide (> 0.25) and wider than
  its death interval; Uganda's death left tail fatter than its case left tail;
* **both anchors re-derived straight from `data/processed/`** — DRC 2026-09-10 = 7022 / 3398 /
  1671 / iso 837 with crude CFR 0.4839, resolved share 0.7219 and naive resolved CFR 0.6703,
  each cross-checked against `metadata['github']['files'][*]['latest_date']` and
  `['latest_value']` and asserted **not** to be a fallback-supplied date; Uganda 2026-07-28 =
  20 / 2 / 18 recoveries / 3525 tested / 0 active contacts / 0 admissions / 15 imported /
  5 local, with 18 + 2 = 20 confirming full outcome resolution and the last new case on
  2026-06-21, **86** days before `forecast_date`;
* **the two-tier provenance is asserted end to end**: 2026-09-11 and 2026-09-12 are asserted
  to be fallback (scrape-layer) rows; the newest fallback entry is asserted to be SitRep
  **n°121** dated 2026-09-12; its claimed `national_cumulative_recovered_cases == "7"` is
  asserted present in the metadata and **absent** from the combined CSV (the pipeline rejected
  it) and absurd against the anchor's 1671; the case/death values the scrape *did* supply
  (7113/3437 and 7200/3475) are asserted carried; and the anchor choice is asserted immaterial
  (p_obs 0.5066 at 09-10 vs 0.5051 at 09-12, |Δ| < 0.005);
* the **previous run's anchor** (2026-09-05 = 6604 / 3175 / 1548 / iso 851) is asserted still
  carried unrevised;
* all three cumulative series asserted monotone; the two `parser_preferred_dates` asserted to
  carry the INSP values (08-08 cases 4294, 08-25 deaths 2744) rather than the mirror's;
* the diagnostics quoted in §4: u_T = 0.9551, cumulative cCFR = 0.5066, the 7/28-day case
  rates 83.7 and 82.0 per day asserted **flat** within 6/day and asserted **not** to satisfy
  a monotone deceleration, the 7-day case rate asserted **higher** than last run's 80.4/d, the
  7-day death rate 43.3/d asserted **higher** than last run's 37.7/d, the 7-day incremental
  CFR 0.517 asserted **above** the cumulative crude 0.4839 and **above** last run's 0.469 and
  within 0.02 of both the 21- and 28-day values, the funnel ratio 12.88 d on 08-28 easing to
  10.00 d at the anchor with the last five daily values inside a 0.5 d band, the isolation
  census inside 813–851 over seven days and 738–869 over ten, the resolved share rising from
  0.7152 and D/(D+R) falling from 0.6722, and all three suspected-case indicators asserted
  dark since 2026-08-04 / 2026-08-04 / 2026-07-11 (42 / 42 / 66 days);
* **the Uganda hold is asserted to be a real hold** — every Uganda `reporting_rate` quantile
  is asserted within one unit in the last printed place of the 2026-09-08 file, and every
  Uganda input field is asserted unchanged, with only `dashboard_updated_relative` allowed to
  read "Updated 49 days ago";
* the implied corrected totals quoted in §4.6 and §5.2 re-derived from the CSV medians;
* the D1 identity ratio p_obs/p_bench = 0.5066/0.390 = 1.299, the realised ρ_d/ρ_c > 1, the
  BDBV case-weighted pool 73/178 = 0.410 with p_bench asserted to sit between the
  meta-analytic 0.328 and that pool, and B3b's 17/43 = 0.395;
* week-on-week movement bounds: DRC ρ_c asserted within 0.02 of last run's and ρ_d asserted to
  have risen, matching §8.

`underreporting_rate` and `underreporting_factor` are computed from the **rounded**
`reporting_rate` quantiles with the tails flipped, so the three rows agree exactly at the
printed precision.
