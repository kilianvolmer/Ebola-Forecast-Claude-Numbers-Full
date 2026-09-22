# Underreporting (ascertainment) nowcast — 2026 Bundibugyo Ebola outbreak

**forecast_date:** 2026-09-22
**Output CSV:** `forecasts/underreporting/2026-09-22_full.csv` (12 rows = 2 countries × 2 metrics × 3 quantities)
**Prior run:** `reasoning/2026-09-15_underreporting-full.md` / `forecasts/underreporting/2026-09-15_full.csv`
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
| `data/processed/DRC_numerical_data_daily.csv` | DRC national daily cumulative **confirmed cases / confirmed deaths / recovered / suspected cases / suspected deaths / suspected in isolation / suspected under investigation**, 2026-05-14 → **2026-09-18** (119 report rows) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance. Three layers: (i) the `INRB-UMIE/BDBV2026-Data` GitHub per-indicator CSVs mirroring the **INSP RDC** daily SitReps — **authoritative**, and this run running to **2026-09-16** for cases (**7475**), deaths (**3605**), recovered (**1798**) and suspected-in-isolation (**905**); (ii) `insp_gap_fallbacks` / `insp_fallback` HTML SitRep-grid scrapes filling dates the mirror lacks — **two new this run, 2026-09-17 (SitRep n°126) and 2026-09-18 (n°127)**; (iii) `insp_parser_preferred_overrides` — two dates (2026-08-08, 2026-08-25) where the INSP PDF parser was preferred over a conflicting mirror value. Newest SitRep referenced: **n°127**, <https://insp.cd/sitrep-n127-mvebdb-18-09-2026/> |
| `data/processed/outdated_INSP_reports.csv` | Superseded-SitRep ledger (3 entries, all ≤ 2026-07-02); no anchor-relevant report has been superseded |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda MoH dashboard snapshots for **2026-07-21** and **2026-07-28** |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new/cumulative confirmed cases, 2026-05-15 → 2026-07-28; **last new case 2026-06-21** |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | `dashboard_as_of_date = 2026-07-28`; `dashboard_updated_relative = "Updated 56 days ago"` (was "49 days ago"); `latest_cumulative_confirmed_cases = 20`; `latest_total_persons_tested = 3525` |
| `data/processed/README_bdbv2026_mobility_data.md` | **First used this run.** In-repo description of the mirrored mobility datasets, including the full content of `cross_border__poe_passengers__static.csv`: **7 DRC health zones with a Uganda point of entry, 4 357 mean daily / 30 500 mean weekly passengers into Uganda** (Ariwara/Odramacaku 448·3 137; Aru/Vurra 566·3 964; Binza/Busanza 131·919; Boga/Ntoroko 264·1 846; Kamango/Busunga 1 308·9 158; Mahagi/Goli 593·4 150; Mutwanga/Mpondwe 1 047·7 326), plus a 44 × 44 IOM DTM displacement history for Ituri/Nord-Kivu. Used as **context** for cross-border exposure and access barriers only — it is static, its observation window is recorded as unknown, and it contains no case or death figure |

Both DRC (INSP/MoH SitRep, via the INRB mirror) and Uganda (national MoH dashboard) are
**national-authority** sources, so no aggregator reconciliation was required. The two
countries' latest reliable dates differ, so **anchors are per-country** (§3).
**No current-outbreak figure in this document comes from the web.** Web use was confined
to *methods and benchmarks* (§1.4), every one of which was re-fetched and re-verified this
run — producing **one new method (M6), one new benchmark (B3f), one partial withdrawal of
last run's reading of B6, and three fresh verbatim details** (§1.4, §8).

**Two deliberate abstentions, recorded.**
1. The benchmark searches again surfaced 2026 publications about *this* outbreak (a *Viruses*
   2026 paper on "the largest documented Bundibugyo virus outbreak", a BDBV evidence-map rapid
   appraisal, a CDC *MMWR* "Notes from the Field" on the 2026 DRC outbreak, and a WHO Disease
   Outbreak News item). **None was opened.** The data discipline for this task is that
   outbreak figures come from the repository and the web supplies only methods and benchmarks.
2. More pointedly than last run, a **search-engine summary volunteered an external
   underreporting multiplier for this very outbreak**. It was not opened, not verified against
   any primary source, and **not used**. It is recorded here because a reader should know that
   an external estimate exists which, if adopted, would imply a materially lower case
   reporting rate than the one published below (§7.16) — but adopting an unverified
   search-summary number would violate both the repository-first rule and the
   no-remembered-numbers rule.

### 1.2 The data-quality story of this run: the scrape layer's failure mode is now *characterised*, and last week's caution is auditable

Three things happened to the ledger's provenance this week, and together they change what the
two-tier structure means.

**(a) The mirror advanced five days, past the rows last week refused to anchor on.**
`metadata['github']['files'][*]['latest_date']` moved 2026-09-10 → **2026-09-16** for all four
indicators used here. The 2026-09-15 run anchored at 09-10 and declined to anchor at 09-11 /
09-12 because those were scrape-layer rows. Those dates are now behind the mirror's frontier,
and the repository still carries **C = 7113 / D = 3437** on 09-11 and **C = 7200 / D = 3475**
on 09-12 — **unrevised**. Last week's caution therefore cost nothing *and* bought nothing,
exactly as it predicted (it quantified the cost at Δρ_c = 0.002).

**(b) The scrape layer repeated its failure — on the same indicator, with the same value.**
`metadata['insp_gap_fallbacks']` for **2026-09-17** (SitRep n°126) reads:

```
national_cumulative_confirmed_cases  = "7541"
national_cumulative_confirmed_deaths = "3639"
national_cumulative_recovered_cases  = "7"      <-- against a series standing at 1798 on 09-16
```

That is character-for-character the same bogus `recovered = 7` the 09-12 scrape emitted
against a series at 1671. The combined CSV again carries **no** recovered value on 09-17: the
pipeline's admissibility filter rejected it a second time.

**(c) So the failure mode is now specific, not generic.** Across the two weeks the scrape
layer has produced **four** case/death pairs (09-11, 09-12, 09-17, 09-18), every one of which
either has been confirmed by the mirror (09-11, 09-12) or continues both series smoothly
(09-17 +66/+34, 09-18 +73/+37), and **two** recovered values, **both** of which were the
literal string `"7"` and both of which were rejected. The scrape layer is reliable for the two
indicators it is being used for and unreliable for the third. Re-running the mutually-unique
admissibility rule assigns `7541 → C, 3639 → D` and `7614 → C, 3676 → D` uniquely and finds
their labels already correct, as it does for all 21 fallback-supplied rows.

**Resolution: anchor at 2026-09-16** (§3). The reason is no longer "the scrape layer might be
garbling columns" — that hypothesis is now largely retired for cases and deaths. It is the
narrower and more defensible one: **09-16 is the last date on which all four indicators the
six signals need are published at all.** The outcome-resolved share (the κ / completeness leg
of §4.3) and the isolation-census funnel ratio (§4.4) are **undefined** on 09-17 and 09-18,
because neither the recovered column nor the isolation census exists there. The arithmetic
cost is again quantified and again negligible: `p_obs` is **0.5020** at 09-16 and **0.5017**
at both 09-17 and 09-18, and combined DRC ρ_c is **0.598** against **0.599**.

**Validation of last week's anchor.** All four values the 2026-09-15 run reported at 2026-09-10
(C = 7022, D = 3398, R = 1671, iso = 837) are still carried unrevised — **4 of 4**. All three
cumulative series remain monotone non-decreasing over their 119 / 119 / 99 observed points, and
the two `parser_preferred_dates` still carry the INSP values (08-08 cases 4294, 08-25 deaths
2744) rather than the mirror's.

### 1.3 What the ledger says about itself, at the anchor

| Indicator | Value | Note |
|---|---|---|
| crude CFR | **3605 / 7475 = 0.4823** | was 0.4839 on 09-10 — **down** |
| outcome-resolved share | **(3605+1798)/7475 = 0.7228** | seventh consecutive weekly rise, but the rise has all but **stalled**: +0.0009 this week against +0.0067 last |
| naive resolved CFR | 3605 / 5403 = 0.6672 | biased up: deaths resolve faster than discharges |
| deaths as a share of resolved outcomes | 0.6672 | falling again (0.6703 on 09-10) |
| suspected cases in isolation | **905** | **+8%** on the prior anchor's 837; the series high is now **938**, set on 2026-09-14 (the previous high was 896 on 2026-08-28) |
| pending investigations per confirmed case | 13 393 / 3973 ≈ **3.37** | both from 2026-08-04, the last date `suspected_cases_under_investigation` was published — now dark for **49 days** |
| `national_cumulative_suspected_cases` | 270 (2026-08-04) | dark **49 days** |
| `national_cumulative_suspected_deaths` | 91 (2026-07-11) | dark **73 days** |

### 1.4 Method and benchmark sources (web — methods and benchmarks only, never current-outbreak counts)

Every source below was **fetched and verified this run**; quotes are verbatim as returned.

| # | Source | What is taken from it |
|---|---|---|
| M1 | Nishiura H., Klinkenberg D., Roberts M., Heesterbeek J.A.P. 2009, *PLoS ONE* 4(8):e6852, delay-adjusted CFR, in the form implemented by the Epiverse-TRACE `cfr` package — <https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html> | Re-verified: `u_t = ∑_{i=0}^t ∑_{j=0}^∞ c_{i−j} f_j / ∑_{i=0} c_i`; corrected CFR θ from `L(θ | C_t, D_t, u_t) = log(u_t C_t choose D_t) + D_t log(θ) + (u_t C_t − D_t) log(1−θ)` |
| M2 | Russell T.W., Golding N., Hellewell J., et al. 2020, *BMC Medicine* 18:332 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC7577796/> | Re-verified verbatim: "the ratio of this baseline CFR to our estimate of the dCFR for a given country can be used to derive a crude estimate of the proportion of symptomatic cases that go unreported". Their version fixes ρ_d = 1 (their baseline is "a baseline CFR of 1.4% (95% CrI 1.2–1.5%)"); generalised here to ρ_c = ρ_d·p_bench/p_obs |
| M4 | The M2 identity applied per 4-week window and recombined, motivated by B6's measured time-variation in reporting | ρ_c,w = clip(ρ_d·p_bench/p_obs,w ≤ 1); ρ_c = Σ_w ΔC_w / Σ_w (ΔC_w/ρ_c,w) — the true-case-weighted (harmonic) mean, which is what "reported ÷ true" means for a cumulative total |
| M5 | Gibbons C.L., Mangen M.-J.J., Plass D., Havelaar A.H., et al. 2014, *BMC Public Health* 14:147 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4015559/> | The **surveillance pyramid**, re-verified: "Under-ascertained infections occur in individuals that do not seek healthcare and hence cannot be captured by surveillance systems"; "Underreported infections are infections in individuals that do seek healthcare, but whose health event is not captured by the surveillance system"; the multiplication factor is **"MF = 100/(percentage reported or ascertained or estimated)"**. Also, on uncertainty: "Many of the studies from the literature review do not report uncertainty for MFs which gives a false impression that we are sure that these point estimates are correct" and "even small degrees of uncertainty in measuring individual components of UE can lead to wide ranges in incidence estimates and MFs" |
| **M6** | **NEW this run.** Lipsitch M., Donnelly C.A., Fraser C., Blake I.M., Cori A., Dorigatti I., Ferguson N.M., Garske T., Mills H.L., Riley S., Van Kerkhove M.D., Hernán M.A. 2015, *PLOS NTD* 9(7):e0003846 — <https://journals.plos.org/plosntds/article?id=10.1371%2Fjournal.pntd.0003846> | The formal statement of the **two biases** this whole analysis turns on, verified verbatim: "Two biases that may affect the estimation of an overall CFR are presented in Table 1: [preferential ascertainment of severe cases and bias due to delayed reporting of death]"; "**The CFR will typically be higher among detected cases than among the entire population of cases**, given that the latter may include individuals with mild, subclinical, and (under some definitions of 'case') asymptomatic presentations"; "Those cases that come to the attention of public health authorities and are entered into surveillance databases will typically be people with the most severe symptoms, who seek medical care, are admitted to hospital, or die". M1 corrects the *second* bias; the D1 identity (§4.1) *measures* the first. It also implies every historical CFR benchmark, being itself measured on detected cases, leans **high** as an estimate of the complete-ascertainment CFR |
| M3 | Jarvis C.I., Gimma A., Finger F., et al. 2022, *PLOS Comput Biol* 18(5):e1008800 | Reporting estimator from transmission-chain data. **Cited as a method that could NOT be applied** (§4.4): it needs case-investigation records naming infectors, which the repository does not hold |
| B1 | WHO Ebola Response Team, *NEJM* 2014;371:1481–95 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4235004/> | Re-verified: onset→hospitalisation **5.0±4.7 d**; hospitalisation→**death 4.2±6.4 d**; hospitalisation→**discharge 11.8±6.1 d**; CFR among cases with definitive outcome **70.8% (95% CI 68.6 to 72.8)** *(identical to last run's re-fetch; the 2026-09-01 run's "69 to 73" is not reproduced)*. Also verbatim: "The true numbers of cases and deaths are certainly higher. There are numerous reports of symptomatic persons evading diagnosis and treatment, of laboratory diagnoses that have not been included in national databases, and of persons with suspected EVD who were buried without a diagnosis having been made." |
| B2 | CEPI, *Bundibugyo Virus — What it is and what it is not* — <https://cepi.net/bundibugyo-virus-what-it-and-what-it-not> | Re-verified: "Previous Bundibugyo outbreaks have had case fatality rates of **between 30 percent and 50 percent**" |
| B3a | Wamala J.F. et al., *Emerg Infect Dis* 2010;16(7) (Uganda 2007 BDBV) — <https://wwwnc.cdc.gov/eid/article/16/7/09-1525_article> | Re-verified: "192 suspected cases, of which 42 (22%) were laboratory positive for the novel species; 74 (38%) were probable, and **77 (40%)** were negative"; "Overall, **39 of the 116 persons with confirmed and probable EHF died (CFR 34%)**". *(The negative count returned as 77 for the second run running, and 42+74+77 = 193 ≠ 192, so the published breakdown is internally inconsistent by one. The 2026-09-08 run's "correction" to 76 stays withdrawn. The load-bearing figure, 39/116, is unaffected.)* |
| B3b | MacNeil A. et al., *Emerg Infect Dis* 2010;16(12) (Uganda 2007 BDBV) — <https://wwwnc.cdc.gov/eid/article/16/12/10-0627_article> | Re-verified: "Fifty-six confirmed cases of EHF were identified; 43 of these were diagnosed on the basis of positive test results from acute-phase specimens"; "Of the 43 cases confirmed from acute-phase samples, **17 deaths occurred, for a proportion of 40%**" → 0.395 |
| B3c | Kratz T. et al., *PLOS One* 2015 (2012 Isiro, DRC BDBV) — <https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0129333> | Re-verified: "**36 confirmed, 21 probable and 5 suspect cases, including 34 fatalities (CFR 54,8%)**"; "The CFR for community cases was 55.9%, i.e. **93.8% for probable** and **22.2% for confirmed** cases". **New verbatim detail this run:** "**CFR of ETC cases (all confirmed) was 50.0%**" — i.e. inside the treatment centre, where ascertainment is complete and care is available, BDBV killed half of those admitted |
| B3d | Izudi J., Bajunirwe F., *J Infect Public Health* 2024;17(1):25–34 | Re-verified (via search index; the ScienceDirect page returned HTTP 403 this run): species-specific pooled CFR from **42 outbreaks in 16 countries**, **Bundibugyo virus 32.8% (95% CI 25.8–40.2)**; Zaire 66.6% (55.9–76.8), Sudan 48.5% (38.6–58.4); overall pooled **60.6% (95% CI 51.6–69.4)** |
| B3e | Nyakarahuka L. et al., *BMC Infect Dis* 2016;16:708 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC5124280/> | Re-verified: "*Bundibugyo Ebolavirus* was the least severe" at **34%**; "The weighted average CFR of Ebola virus disease was estimated to be **65.0% [95% CI (54.0–76.0%)**]" |
| **B3f** | **NEW this run.** Paasi G., Okware S., Olupot-Olupot P. 2025, *J Epidemiol Glob Health* 15(1):130 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12605935/> | A rapid systematic review / meta-analysis of **seven** laboratory-confirmed Ebola outbreaks in Uganda 2000–2023 (15 reports, 741 confirmed cases, 358 deaths). Verified: "The pooled CFR was **45.4% (95% CI: 26.2%–65.2%; I² = 87.8%)** across seven outbreaks"; by species, Sudan 44.6%, **Bundibugyo 24.8%**, Zaire 100%; and — the part that cuts the other way — "each additional day from first case report to specimen collection was associated with a significant increase in CFR (**β = 0.142** on the transformed scale; **p = 0.025**; R² = 62%), translating to an approximate absolute increase of **3.8% points in CFR per day** at a baseline risk of 45%". *Caveat recorded: two separate fetches of this paper returned mutually inconsistent underlying case/death extractions for the 2007 BDBV outbreak while returning **24.8% (95% CI 18.2–32.1)** consistently; only the pooled figure and the delay coefficient are used, and the BDBV arm rests on a single study.* |
| B4 | WHO, *Ebola 2018-2020 North Kivu–Ituri* final tally — <https://www.who.int/emergencies/situations/Ebola-2019-drc-> | Re-verified: "Total of **3481 cases (3323 confirmed, 158 probable)**. Of these, **2299 people died** and **1162 survived**" → confirmed share of known deaths ≥ (2299−158)/2299 = **0.931**, a **strict** lower bound by B5 |
| B5 | Medley A.M., Mavila O., Makumbi I., et al., *MMWR* 2020;69:14–19 — <https://www.cdc.gov/mmwr/volumes/69/wr/mm6901a4.htm> | Re-verified at table-row level. DRC's **probable** criteria are four: "Clinician suspects Ebola"; "**Suspected case in a person who is dead and has an epidemiologic link to Ebola**"; "Suspected case in a person who is **alive** and has an epidemiologic link to Ebola"; "Suspected case in a person who is dead with an epidemiologic link to a confirmed case". **New detail this run:** DRC's **confirmed** criteria are likewise three, not one — "Suspected case of Ebola with an RT-PCR positive result", "Suspected case of Ebola with **IgM antibodies** to Ebola virus", "Suspected case with a positive laboratory result". The confirmed class is therefore slightly *broader* than PCR-only (mildly favourable for confirmed/known), while the probable class remains broader than the dead-and-unswabbed class (which is why B4's 0.931 is a strict lower bound) |
| B6 | Dalziel B.D., Lau M.S.Y., Tiffany A., et al., *PLoS NTD* 2018;12(1):e0006161 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC5806896/> | Re-verified: "Midline estimated reporting rate in Western Area Urban on Oct 20, 2014 was **0.68 (credible interval: {0.45, 0.73})**", with **0.55, 0.27 and 0.33** for Western Area Rural, Bombali and Bo; prior literature Gignoux 0.33, CDC 0.40, Scarpino 0.83. **PARTIAL WITHDRAWAL of last run's reading:** this run's fetch returns "Reporting rates increased over the course of the epidemic in all districts in the data, so that **by March 30, 2015, reporting rates in all districts were estimated to be at or above** [0.83]", and that "By **January 5, 2015**, Western Area Urban had reached **0.96**, while Bombali and Bo '**remained close to their initial values**'". So the rural lag was real but **≈3 months, not permanent** — last run's "rural districts stuck near 0.27–0.33" framing overstated the adverse case (§8) |
| B7 | Meltzer M.I., Atkins C.Y., Santibanez S., et al., *MMWR Suppl* 2014;63(3):1–14 — <https://www.cdc.gov/mmwr/preview/mmwrhtml/su6303a1.htm> | Re-verified: "A potential underreporting **correction factor of 2.5** also was calculated" → reporting rate 0.40 |
| B8 | Gignoux E., Idowu R., Bawo L., et al., *Emerg Infect Dis* 2015;21(12):2265–2267 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/> | Re-verified: MOHSW database **227**, Montserrado County ETU database **99**, **25** in both; Chapman estimate "**876 (95% CI 608–1,143)**" → 227/876 = **0.26** on the MOHSW list alone, 301/876 = **0.34** on the union |
| B8b | Polonsky J.A., Böhning D., Keita M., et al., *Emerg Infect Dis* 2021;27(12):3063–3072 — <https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article> | Re-verified: DRC 2018–2020 Beni, "**913 confirmed and 10 probable** EVD case-patients"; "80,556 contacts, of whom 6,375 were duplicates … resulting in **74,181 contacts to trace**"; contact tracing identified "almost all (n = 792, **99%**)" of case-patients with any contacts but only "half (n = 207, **48%**)" of case-patients with infected contacts |
| B9 | Gayedyu-Dennis D., Fallah M.P., Drew C., et al., *J Infect Dis* 2022;227(7):878–887 (PREVAIL, Liberia) — <https://pmc.ncbi.nlm.nih.gov/articles/PMC10319948/> | Re-verified verbatim: "Among the **1909 contacts**, 1687 (88%) were uninfected and **222 (12%) were infected**; **115 (6%)** had paucisymptomatic or asymptomatic EBOV infection and **107 (6%) had unrecognized EVD**". A **direction-only** signal |
| B10 | WHO Disease Outbreak News, 16 May 2019 (DRC EVD) — <https://www.who.int/emergencies/disease-outbreak-news/item/16-may-2019-ebola-drc-en> | Re-verified: "Of the total deaths (1147) currently listed in surveillance systems, approximately **two thirds (68%) occurred outside of ETCs**"; "Community deaths denote all EVD (confirmed and probable) cases who died outside of an ETC/TC. This includes cases who die at home, as well as those who die within public/private hospitals and other health centres" |
| B11 | Bower H., Glynn J.R., *Scientific Data* 2017;4:160133 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC5283061/> | Re-verified: seroprevalence in asymptomatic people with known case-contact **3.3% (95% CI 2.4–4.4, P<0.001)** — asymptomatic infection is **excluded** from the "true cases" target (§7.8) |
| B12 | Worden L., Wannier R., Hoff N.A., et al., *PLOS NTD* 2019;13(8):e0007512 — <https://journals.plos.org/plosntds/article?id=10.1371%2Fjournal.pntd.0007512> | Re-verified: "we estimated the proportion of reported cases (out of all known cases) in DRC to range from a low of **68%** to a high of **96%**" |
| B13 | Warsame A., Eamer G., Kai A., et al., *BMC Medicine* 2023;21:484 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC10696665/> | Re-verified: "A total of **14,624 dispatch alerts** were recorded in the Red Cross SDB database between 6 August 2018 and 10 October 2019"; **99%** responded to, **89% within 24 h**; **61%** of SDBs successful overall against an 80% target; oral-swab collection **93.6% (11,469/12,260)** complete for community deaths; insecurity events raise the odds of an unsuccessful burial **1.73-fold (95% CI 1.47–2.03)**. *(Two figures returned slightly differently from last run: community/family non-acceptance as "13% of SDB responses" vs last run's "12.5% (1,754/14,035)", and the confirmed-case SDB success rate as 91% vs 90.5%. Neither is load-bearing; see §7.14.)* |

### 1.5 Analysis scripts (this run)

The task for this run forbade modifying any repository file other than the two outputs, so
this run's scripts live in the session scratchpad rather than in `scripts/`, under
`…/scratchpad/underreporting_run/` (a private subdirectory: the session scratchpad root is
shared with the other forecasting agents running this week, and a filename collision there
was observed and avoided). They **import**
`scripts/underreporting_cfr_deconv_2026-09-15.py` unmodified and override only its three date
constants (`ANCHOR`, `SERIES_END`, `PROVISIONAL`), so the estimator code is the same vetted
code as last week's, driven to this week's anchor.

| Script | Purpose |
|---|---|
| `underreporting_run/deconv_2026-09-22.py` | Provenance-aware loading and column re-identification; section (0) comparing what each SitRep-grid scrape *claimed* against what the CSV *carries* (which surfaces the rejected 09-17 `recovered = 7`); section (0b) validating the previous run's anchor; **new section (0c)** checking the rows last run declined to anchor on against the now-advanced mirror; Nishiura (M1) delay-adjusted CFR + convolution LS + joint deaths/recoveries Poisson MLE with a recovery-completeness nuisance + free-delay Poisson back-calculation on **eight** windows + expanding-window drift + delay / post-mortem / κ sensitivity + the window-decomposed CFR identity (M4) + death-side resolved-outcome diagnostic + anchor-choice sensitivity + a dark-indicator census + a monotonicity audit |
| `underreporting_run/mc_2026-09-22.py` | 400 000-draw Monte-Carlo synthesis (seed 20260922); every CFR input recomputed from `data/processed/`; CSV writer; p_bench / p_obs / D4 / route-weight / confirmed-known / known-true / anchor-choice sensitivity grid |
| `underreporting_run/selfcheck_2026-09-22.py` | **348** automated validity / coherence / provenance checks on the output CSV — all pass (§9) |

---

## 2. Countries included / excluded

* **DRC — INCLUDED.** Active, ongoing transmission. Confirmed cases rose 6942 → 7475 in the
  seven days to the anchor (**+533 = 76.1/day**) and deaths 3349 → 3605 (**+256 = 36.6/day**).
  Case rates over 7/14/21/28 days are **76.1 / 80.9 / 80.0 / 78.0** per day — still **flat**
  and oscillating, not trending: the week-on-week series reads 88.3 → 74.7 → 88.4 → 89.3 →
  72.0 → 78.3 → 85.7 → **76.1** cases/day, and 76.1 is *not* the lowest week in that run (72.0
  and 74.7 already occurred); on a *rolling* basis a 7-day case rate at or below today's was
  last seen on 2026-08-31 (75.7/day). **Deaths, however, are decelerating cleanly for the first time
  in three weeks:** 36.6 (7 d) < 38.1 (14 d) < 39.0 (21 d) ≈ 38.9 (28 d), a monotone ordering,
  and 36.6/day **ties** the lowest rolling 7-day death rate seen since mid-July — the same
  36.57/day was last recorded on 2026-08-28, so this is a return to that floor, not a new low.
* **Uganda — INCLUDED**, with the caveat stated plainly. It is a genuine cross-border
  outbreak, **not** a medevac artefact: of 20 confirmed cases, **15 imported and 5 locally
  acquired** (`numerical_data_uganda_numerical_values.csv`), so autochthonous transmission
  did occur. But transmission is almost certainly **interrupted**: last new confirmed case
  **2026-06-21**, i.e. **37 days** before the Uganda anchor and **93 days** before
  `forecast_date` — more than 2× the 42-day (two-incubation-period) rule — with
  `current_admissions = 0`, `active_contacts_under_follow_up = 0`, 821/831 contacts (98.8%)
  having completed 21-day follow-up, and all 20 outcomes resolved (18 recoveries + 2 deaths).
  The estimate therefore applies to Uganda's **cumulative outbreak totals**, not to ongoing
  incidence. No end-of-outbreak declaration appears in the repository, so Uganda is retained
  rather than dropped.
* **Excluded: none.** The repository contains no other country's series — in particular
  **no single-imported / medevac-only case record** — so no country had to be dropped on
  that ground.

---

## 3. Anchor

| Country | anchor_date | Anchor values (reported, **confirmed**) |
|---|---|---|
| **DRC** | **2026-09-16** | **7475 confirmed cases, 3605 confirmed deaths** (also 1798 recovered, **905** suspected cases in isolation) — all four from the authoritative GitHub mirror, **no re-identification of any kind** |
| **Uganda** | **2026-07-28** | **20 confirmed cases, 2 confirmed deaths** (also 18 recoveries; 0 admissions; 0 active contacts; **3525 persons tested**; 604 alerts / 594 verified; 831 contacts listed / 821 completed; 5465 travellers screened; 15 imported / 5 local) — MoH dashboard |

**Why 2026-09-16 for DRC and not 2026-09-18.** The argument has *changed* from last week, and
it is worth saying which part survived.

1. **Signal availability — the load-bearing reason.** Two of the six signals combined below
   are simply **undefined** on 09-17 and 09-18: the outcome-resolved share (the κ /
   completeness leg of §4.3) needs the recovered column, and the funnel ratio (§4.4) needs the
   isolation census. Neither is published on either date. 09-16 is the last date all four
   indicators exist.
2. **Provenance — weaker than last week, and honestly so.** 09-17 and 09-18 are scrape-layer
   rows, and the 09-17 scrape again emitted `recovered = 7`. But the mirror has now overtaken
   the 09-11/09-12 scrape rows **without revising them** (§1.2), so the generic worry that the
   scrape layer garbles case and death columns is largely retired. What survives is the
   specific, twice-observed fact that its *recovered* value is garbage — which is a reason to
   distrust that column, not the case/death columns.
3. **It costs nothing.** `p_obs` = **0.5020** at 09-16 vs **0.5017** at both 09-17 and 09-18
   (Δ = −0.0003 against a logit sd of 0.210), and combined DRC ρ_c = **0.598** vs **0.599**.

The 09-17/09-18 values are still *used*, as a forward consistency check: they continue both
series smoothly (+66/+34 and +73/+37) and their labels pass the independent admissibility
test. They are simply not what the published anchor is pinned to. The DRC anchor is **6 days**
before `forecast_date`; Uganda's is **56 days** before.

---

## 4. DRC

### 4.1 Signal D1 — delay-adjusted CFR vs the BDBV benchmark (→ **cases**)

The reported crude CFR (0.4823) is biased **down** because only 72.3% of confirmed cases have
a recorded outcome; the naive resolved CFR (0.6672) is biased **up** because deaths resolve
faster than discharges. **M6 (Lipsitch, new this run) is the formal statement of why the
resulting number is informative at all**: "The CFR will typically be higher among detected
cases than among the entire population of cases, given that the latter may include individuals
with mild, subclinical … presentations." I deconvolved the repository's own daily series
against the B1 delay pmfs discretised as gammas:

| Estimator | Adjusted CFR among **ascertained** cases |
|---|---|
| Nishiura (M1), deaths-only, B1 central delays (u_T = **0.9608**) | **0.5020** |
| Joint deaths+recoveries Poisson MLE at κ̂ = **0.549** | **0.5020** |
| Poisson back-calculation, delay **estimated from the data**, full series | 0.514 *(sd pegs the 30 d bound)* |
| … mature series (from 2026-06-13) — sd 16.54 d | 0.520 |
| … last 12 weeks (from 2026-07-10) — sd 3.69 d | 0.525 |
| … last 9 weeks (from 2026-07-31) — sd 4.49 d | 0.517 |
| … last 7 weeks (from 2026-08-14) — mean **23.77** d | 0.468 |
| … last 5 weeks (from 2026-08-28) — mean **24.71** d | 0.459 |
| … last 4 weeks (from 2026-09-04) — mean **23.08** d | 0.474 |
| … last 3 weeks (from 2026-09-10) — mean **23.05** d | 0.483 |
| … same joint MLE with κ fixed at 0.4 / 0.5 / 0.6 / 0.8 / 1.0 | 0.458 / 0.487 / 0.518 / 0.581 / 0.642 |
| Convolution LS, deaths only | 0.547 |
| Joint LS, no κ nuisance | 0.629 |
| Nishiura, faster confirm→outcome (2.5/4.0 d) | 0.493 |
| Nishiura, longer onset-basis delays (7.5/6.8 d) | 0.520 |
| Nishiura, slow delays (9.0/5.0 d) | 0.529 |
| Post-mortem-confirmation mixture (φ = 0.2 / 0.35 / 0.5) | 0.498 / 0.495 / 0.492 |

Four diagnostics matter this run, and **three of them are adverse to last run's confidence**.

1. **The expanding-window cCFR is no longer a plateau — it has declined for three consecutive
   readings.** The ten-reading series is 0.4263 (07-15) → 0.5077 (07-22) → 0.4886 → 0.4932 →
   0.5042 → 0.5079 → 0.5066 → **0.5084 (09-02) → 0.5056 (09-09) → 0.5020 (09-16, anchor)**.
   The band across the last eight is still narrow (0.4886–0.5084), but "flat plateau" and
   "slow monotone decline" are different objects, and the last three readings are the latter.
2. **The incremental CFR has now been below the cumulative crude for two consecutive weeks.**
   Week-on-week: 0.522 → **0.462** (09-02→09-09) → **0.480** (09-09→09-16); the 7-day value is
   0.480 and the 14-day 0.470, both below the crude 0.4823, while the 21- and 28-day values
   (0.487, 0.498) are above. Last run recorded a one-week dip to 0.469, called it noise when it
   rebounded to 0.517, and drew the lesson "nothing in this run is moved on a single week's
   reading". **That lesson is honoured here and also cuts the other way:** two consecutive
   weeks is not one, so the possibility that the CFR excess is genuinely easing is now carried
   as an open direction rather than dismissed — but it is *not* banked as improved case
   ascertainment either, because the same two weeks saw the death rate fall 15% (43.3 → 36.6
   per day), which lowers an incremental CFR without any change in case ascertainment at all.
3. **The free-delay back-calculation deteriorated, and the "identified" flag is misleading.**
   The θ range widened to **0.459–0.525** (last run: 0.511–0.531). The four most recent windows
   return delay **means of 23–25 days** with small sds — which is not a clinical finding but the
   signature of a delay that is **weakly identified when incidence is flat**: with a nearly
   constant case series, the convolution is almost invariant to the delay's location, so the
   optimiser is free to wander and θ collapses towards the recent raw incremental CFR. The
   medium windows (mature / 12 w / 9 w), where growth still varies, give 0.517–0.525 and are
   the informative ones.
4. **The two completeness diagnostics disagreed for the first time in three runs.** The
   outcome-resolved share rose a seventh week but by only **+0.0009** (0.7219 → 0.7228, against
   +0.0067 last week), and κ̂ **reversed**, 0.556 → **0.549**, after two consecutive rises.
   D/(D+R) did fall again, 0.6703 → 0.6672.

The nowcast target is the **cumulative** undercount, so the cumulative-ledger cCFR (0.5020)
is the right centre; window-level variation is handled by the decomposition in §4.2.

→ **p_obs (delay-adjusted CFR among ascertained cases) = 0.5020 cumulative, with a
logit-normal sd WIDENED to 0.210** (from 0.204; 90% ≈ 0.416–0.587). Widened, not narrowed,
for the three reasons above: a three-reading decline is not a plateau, the back-calculation's
θ range widened by a factor of ~1.6, and κ̂ reversed. The interval covers the post-mortem
mixture floor (0.492), the fast-delay case (0.493), the recent weakly-identified
back-calculations (0.459–0.483), the informative ones (0.517–0.525), the slow-delay ceiling
(0.529) and the κ = 0.5–0.6 band.

**Benchmark p_bench** — the CFR that would be observed under complete ascertainment.
**Applied benchmark: mean HELD at 0.390, sd WIDENED 0.068 → 0.074** → Beta draws median
**0.388**, 50% [0.339, 0.440], 90% [0.271, 0.515]. The constituents:

> **Case-weighted pool of the two primary BDBV investigations** (the primary estimator):
> Uganda 2007 (B3a) 39/116 = 0.336 and DRC 2012 Isiro (B3c) 34/62 = 0.548, pooled
> **(39+34)/(116+62) = 73/178 = 0.410**.
> **Species-specific meta-analytic pools**: Izudi & Bajunirwe 2024 (B3d) **32.8%**
> (95% CI 25.8–40.2); Nyakarahuka et al. 2016 (B3e) **34%**; **NEW — Paasi et al. 2025 (B3f)
> 24.8%** (95% CI 18.2–32.1), from a Uganda-only review of seven outbreaks.
> **Confirmed-only cross-check** (B3b): 17/43 = **0.395** among acute-confirmed Uganda-2007
> BDBV cases.
> **In-ETC cross-check** (B3c, new verbatim this run): "CFR of ETC cases (all confirmed) was
> **50.0%**" — inside the treatment centre, with complete ascertainment of those admitted.
> **Range check** (B2): CEPI "between 30 percent and 50 percent".

**Why the mean is held and only the spread moves.** Two genuinely new pieces of evidence
arrived this week and they point in **opposite** directions, which is the textbook case for
keeping the centre and widening:

* **Downward.** B3f is a *third* independent species-specific pooled estimate and the lowest
  yet, **0.248**, below the previous distribution's 5th percentile (0.281). M6 reinforces the
  direction: every one of these benchmarks is a CFR among *detected* cases, and Lipsitch states
  plainly that such a CFR is "typically higher … than among the entire population of cases", so
  all of them lean high as estimates of the complete-ascertainment CFR.
* **Upward.** The *same* paper (B3f) measures that **diagnostic delay raises outbreak-level
  CFR**: β = 0.142 per day from first case report to specimen collection (p = 0.025, R² = 62%),
  ≈ +3.8 percentage points per day at a 45% baseline. DRC 2026 is a very large outbreak in an
  insecure zone with a visibly congested confirmation funnel (§4.4). If its true, fully
  ascertained CFR is genuinely higher than the historical BDBV pooled value because patients
  reach care later, then part of the observed 0.5020-vs-0.390 excess is **real severity, not
  missing mild cases**, and ρ_c is *higher* than the identity implies.

Holding a mean while widening its spread is the only combination that represents "we learned
two things and they cancel". A per-case probability is still properly estimated by
**case-weighting** (0.410) rather than by pooling outbreak-level proportions (0.248–0.34),
which is why the centre stays nearer the pool than the meta-analyses.

**Arithmetic.** With ρ the reporting rate, p_obs = (ρ_d/ρ_c)·p_true, so

> **ρ_c = ρ_d × p_bench / p_obs = ρ_d × 0.390/0.5020 = 0.7769 · ρ_d = 0.7769 × 0.765 = 0.594.**

This is the M2 (Russell) identity generalised to imperfect death ascertainment. The
**28.7%** CFR excess over benchmark (0.5020/0.390 = 1.287, down from 1.299) is the direct
arithmetic signature of missing **milder** cases: a missed mild case removes a survivor from
the denominator only, inflating the apparent CFR.
→ **D1 ρ_c (full Monte-Carlo, median of the ratio) = 0.583, 50% [0.489, 0.687],
90% [0.372, 0.856].**

### 4.2 Signal D1b — the same identity applied per 4-week window (→ **cases**)

Applying one cumulative cCFR to an 18-week ledger assumes ascertainment was constant over
those 18 weeks. B6 measured the opposite. So the identity is applied window by window
(method M4) and recombined as a **true-case-weighted harmonic mean**, which is what
"reported ÷ true" means for a cumulative total:

| window | ΔC | ΔD | raw ΔD/ΔC | **p_obs,w** (delay-adjusted) | ρ_c,w/ρ_d at p_bench 0.390 |
|---|---|---|---|---|---|
| 2026-05-28 … 06-24 | 1030 | 287 | 0.279 | **0.3103** | 1.000 (clipped) |
| 2026-06-25 … 07-22 | 1750 | 965 | 0.551 | **0.6534** | 0.597 |
| 2026-07-23 … 08-19 | 2385 | 1247 | 0.523 | **0.5080** | 0.768 |
| 2026-08-20 … 09-16 | 2185 | 1089 | 0.498 | **0.4888** | 0.798 |

Recombined: **7350 / (1030/1.000 + 1750/0.5970 + 2385/0.7677 + 2185/0.7979) = 0.7495**,
against the cumulative form 0.390/0.5020 = **0.7769** — i.e. the window decomposition implies
an *effective* cumulative p_obs of 0.390/0.7495 = **0.5203** rather than 0.5020, a
**3.5% downward** correction to ρ_c (was 2.1% last run). The mechanism is unchanged: the
badly-ascertained middle windows carry more true cases than the cumulative average implies,
and harmonic weighting gives them their proper weight.

Two honest caveats.

* **The window edges move with the anchor**, so week-to-week comparison of individual
  `p_obs,w` values is *not* like-for-like. Last run's windows began 05-22; this run's begin
  05-28. The middle window's 0.6534 is high partly because the 2026-07-22 harmonisation batch
  (+369 cases / +236 deaths, batch CFR 0.640) now sits at its right-hand edge instead of
  straddling two windows. The **profile** is the comparable object, and it reads: the CFR
  excess built up through July and is now **easing monotonically across the last two windows**
  (0.6534 → 0.5080 → 0.4888), where last run it merely "stopped rising".
* **This route still barely moves the answer.** The weight sensitivity in §4.6 shows
  ρ_c = 0.601 at zero weight on D1b and 0.594 at full weight — a 0.007 span, up from 0.002 last
  run but still small, because the first window's ρ_c,w clips at 1.0 (its p_obs,w of 0.310 is
  *below* p_bench) and that clip offsets much of the harmonic penalty. Its value is as a
  **robustness check that the cumulative-cCFR form is not materially biased by ascertainment
  drift**, not as a lever.

→ **D1b ρ_c = 0.574, 50% [0.483, 0.669], 90% [0.368, 0.811].** In the Monte Carlo, D1 and
D1b share the same delay/model shock draw-by-draw, so they are coherent rather than two
independent guesses.

### 4.3 Signal D2 — community deaths, unsafe burials, confirmed-only ledger (→ **deaths**)

ρ_d is built as (confirmed ÷ known deaths) × (known ÷ true deaths) — exactly the Gibbons
surveillance pyramid (M5). *known/true* is the **under-ascertainment** leg (a death that never
reaches any part of the system, i.e. one occurring in an individual who does "not seek
healthcare and hence cannot be captured by surveillance systems"), and *confirmed/known* is
the **underreporting** leg (a death the system knows about but which is never swabbed and so
never enters the confirmed column). Gibbons also makes explicit that `underreporting_factor`
in the CSV **is** the multiplication factor, "MF = 100/(percentage reported)".

**Both legs are HELD this week.** The parameterisation is unchanged from 2026-09-15; only the
structural shock moves, and it moves *wider*.

* **confirmed/known — Beta(mean 0.878, sd 0.066), HELD.**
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

  **Why held rather than nudged for a third week.** *In favour of a nudge up:* the
  death-confirmation **load fell 15%** — 43.3 → **36.6 deaths/day**, back to the lowest rolling
  7-day level seen since mid-July (36.57/day, last recorded 2026-08-28) and a genuinely
  favourable signal, since swab and burial teams are the
  binding constraint on confirmed/known; D/(D+R) fell again (0.6703 → 0.6672); the resolved
  share rose a seventh week; and B5, re-read at table level, shows DRC's **confirmed** class
  includes IgM serology and "a positive laboratory result", not PCR alone, so it is slightly
  broader than assumed. *Against:* κ̂ **reversed** (0.556 → 0.549) after two rises, the
  resolved-share rise all but stalled (+0.0009), and the confirmation funnel **re-congested**
  (§4.4). Two favourable indicators reversed and one new adverse one opened; the net is
  indistinguishable from zero, and a weekly ratchet that only ever goes up is a modelling
  failure mode. Held far **below** the 0.93 modern anchor because the 2026 confirmed-death load
  is still ~**11×** the 2018-20 daily average (2299 deaths / 694 days = 3.3/day vs 36.6/day
  here), the zone is insecure / M23-affected — B13 measures insecurity events at an odds ratio
  of **1.73 (95% CI 1.47–2.03)** for burial failure — only 61% of SDBs met the full
  "successful" definition, and the ledger is confirmed-only.
* **known/true — Beta(mean 0.862, sd 0.075), HELD.**
  Deaths that never generate any alert at all: concealed or unsafe burials, distrust-driven
  avoidance, deaths in insecure/M23-affected zones. B10 shows **68%** of DRC EVD deaths occur
  outside ETCs, i.e. exactly where an alert is optional; B3c shows community BDBV deaths
  escaping testing carry a **93.8%** CFR, so they are real deaths rather than
  misclassification. **The temptation this week was to nudge up**, because the alert net
  visibly *widened*: the isolation census set a new series high of **938** on 2026-09-14
  (previous high 896) and stands at **905** at the anchor, **+8%** on the prior anchor's 837.
  But over the same days confirmations fell **9%** (83.7 → 76.1/day), and a census that rises
  while throughput falls is **ambiguous** between "the net is catching more suspects" (which
  would raise known/true) and "the pipeline is processing fewer of them" (which would not).
  The ambiguity blocks the nudge. There is still **no in-repo measurement** of this quantity,
  so sd stays deliberately wide at 0.075.
* Product (mean ≈ 0.7568) plus a logit-scale structural shock **widened 0.098 → 0.100** →
  **ρ_d = 0.765, 50% [0.700, 0.821], 90% [0.597, 0.888].**

  **The shock widening is a deliberate undo.** Last run narrowed 0.100 → 0.098 explicitly on
  the premise that "the funnel ratio is now stable rather than merely falling". That premise is
  **falsified** this week (§4.4), so the narrowing is reversed. In the interest of not
  overselling: at 3 decimal places this changes the printed quantiles by at most 0.001. It is
  recorded because the *reason* matters more than the magnitude — a parameter moved on a stated
  premise should move back when the premise fails.

### 4.4 Signal D3 — funnel pressure, testing backlog, harmonisation batches, contact-tracing gaps (widens both)

**The headline of this week: last run's principal "resolved" finding un-resolved itself.**

*Re-opened: the confirmation funnel is congesting again.* Expressing the suspect-isolation
census in days of confirmations (census ÷ 7-day confirmed-case rate):

| date | isolation census | 7-day confirmation rate | census in days of confirmations |
|---|---|---|---|
| **2026-08-28** | **896** (previous series high) | 69.6/d | **12.88 d** ← previous peak |
| 2026-09-10 (last anchor) | 837 | 83.7/d | **10.00 d** ← the "equilibrium" last run reported |
| 2026-09-13 | 905 | 81.7/d | 11.08 d |
| **2026-09-14** | **938** (NEW series high) | 84.0/d | 11.17 d |
| 2026-09-15 | 930 | 80.1/d | 11.60 d |
| **2026-09-16** (anchor) | **905** | **76.1/d** | **11.89 d** |

The ratio rose **monotonically on every observed day since the last anchor**, 10.00 → 11.08 →
11.17 → 11.60 → **11.89 d**, the highest reading since the 08-28 peak, and it did so through
*both* channels at once: the census up 8% and the confirmation rate down 9%. Last run described
a "system running at equilibrium" and narrowed two parameters on that basis. It is not at
equilibrium. Suspects are accumulating faster than they are being confirmed. Most of that
excess is **backfill** — suspects who will be confirmed later, which is out of scope for a
permanent-undercount nowcast — but a congested funnel is also the condition under which
suspects abscond, are lost to follow-up, or die and are buried before a swab, which *is* in
scope. Both parameters narrowed on the equilibrium premise are widened back (§4.3, §4.6).

*Still open, and now two weeks old: the direction of the CFR excess.* The 7- and 14-day
incremental CFRs (0.480, 0.470) sit below the cumulative crude (0.4823) for a second
consecutive week, and the most recent 4-week window's p_obs,w (0.4888) is the lowest of the
four. Three readings remain compatible with this, and the repository cannot separate them:
(i) case ascertainment is genuinely improving (helps ρ_c); (ii) the true CFR is falling as
care improves, which would mean p_bench should be *lower* (hurts ρ_c); (iii) death
ascertainment is deteriorating (hurts ρ_d). The 15% fall in the death rate over the same
period is consistent with all three. **Nothing is banked in any direction**; the ambiguity is
carried in the widened structural shock.

Other D3 components:

* **The entire left-hand side of the funnel is dark, and a week darker.**
  `national_suspected_cases_under_investigation` has not been published for **49 days** (last
  value 13 393 on 2026-08-04, ≈**3.37** pending investigations per confirmed case);
  `national_cumulative_suspected_cases` for **49 days**; `national_cumulative_suspected_deaths`
  for **73 days**. These are exactly the indicators that would settle both the
  district-heterogeneity question and the alert-generation denominator, and exactly the ones
  not being published.
* **Contact-follow-up gap (B8b).** The best DRC-specific measurement is a unilist
  capture–recapture on 2018–2020 (913 confirmed + 10 probable cases, 74 181 contacts to trace):
  contact tracing detected **99%** of case-patients with any contacts but only **48%** (207 of
  an estimated 434) of case-patients whose contacts became infected. Even in an outbreak whose
  overall ascertainment was good, the contact-tracing arm alone missed roughly half of the
  transmission-relevant cases. At ~76 confirmed cases/day the load per tracer is far higher
  here, which bounds how much credit that arm can be given and is a key reason ρ_c's 90%
  interval extends down to 0.42.
* **Care-seeking and access barriers, with in-repo context.** The mobility README records
  **4 357 mean daily passengers** crossing from seven DRC health zones into Uganda through
  seven points of entry (30 500 weekly), and a 44 × 44 IOM DTM displacement matrix covering
  Ituri, Nord-Kivu and adjacent zones over ~10 years. Both describe a population that moves
  across and away from the affected zones — the conditions under which a case presents
  somewhere other than where it was counted, or not at all. Neither is a measurement of
  ascertainment and neither enters the arithmetic; they are cited as the in-repo evidence that
  the access-barrier channel is real rather than assumed.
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
  a batch that death-heavy is direct evidence that community deaths enter the ledger late, and
  that some never enter at all.
* **Between-district heterogeneity remains unresolvable from a national aggregate**, though
  this week's B6 re-fetch makes the analogue evidence slightly *less* adverse than last run
  claimed (§8): reporting rates did reach "at or above" 0.83 in all Sierra Leonean districts
  by 30 March 2015, with the capital at 0.96 by 5 January 2015 and Bombali/Bo still "close to
  their initial values" at that date. So the rural lag was ≈3 months, not permanent. A national
  ρ_c of 0.60 is still equally consistent with a uniform 0.60 and with 0.80/0.40 across served
  and insecure zones, and the repository holds no sub-national breakdown at all.
* **Gibbons (M5) on uncertainty**, verified verbatim: "even small degrees of uncertainty in
  measuring individual components of UE can lead to wide ranges in incidence estimates and
  MFs". That is the methodological licence for the deliberately wide 90% bands here.
* B1's own verified mechanism statement — symptomatic persons "evading diagnosis and
  treatment", laboratory diagnoses "not … included in national databases", and suspected EVD
  cases "buried without a diagnosis having been made" — is the qualitative three-channel
  description of exactly what D3 is widening for.

### 4.5 Signal D4 — analogue prior on EVD case reporting rate (→ **cases**)

Independent of the CFR route. Anchors: B8 capture–recapture **0.26** on the MOHSW list alone
(0.34 on the union of both lists; cited as 0.33 by B6); B7 CDC **0.40**; B6 districts
0.27–0.68 in Oct-2014 rising to ≥0.83 by Mar-2015; Scarpino 0.83; B12's DRC-specific
**0.68–0.96** for North Kivu 2018-19; and B9's finding of unrecognised symptomatic EVD equal
to 6% of a followed household-contact cohort as a floor-side reminder that even intensive
follow-up misses cases.

DRC 2026 is adjusted **upward** from the West-Africa early-epidemic mass (standing INRB/INSP
EVD surveillance and laboratory architecture, daily national SitReps, a large visible alert
pipeline) but **downward** from B12's DRC-2018-19 range, because the 2026 case load is
~**15×** the 2018-20 daily average (3481 cases / 694 days = 5.0/day vs 76.1/day here) and the
zone is insecure.

**HELD at 0.608 (sd 0.133) for a fourth run**, and again the two sides genuinely cancel:

* *Upward, and new:* the B6 re-fetch **partially withdraws** last run's adverse reading. All
  districts reached ≥0.83 by 30 March 2015; the rural lag was ~3 months rather than open-ended.
  Last run declined to nudge D4 up specifically because of the stronger adverse reading, so
  this is a real (if modest) upward argument. Add 18 weeks of ledger, a seventh consecutive
  week of rising outcome resolution, and a mirror that has now overtaken and confirmed the
  rows last run treated as provisional.
* *Downward, and new:* the confirmation funnel **re-congested** to 11.89 days, its highest
  since 2026-08-28, with the isolation census at a new series high — an adverse argument of
  comparable size that did not exist last week.
* *Neutral-to-downward:* the epidemic is still **not declining** (76.1 / 80.9 / 80.0 / 78.0
  cases/day over 7/14/21/28 d; week-on-week 85.7 → 76.1 but with lower weeks already in the
  record at 72.0 and 74.7), so B6's maturation premise — which the 2026-09-01 run wrongly
  banked and the 2026-09-08 run correctly un-banked — is still not met.

→ **ρ_c^D4 ~ Beta(mean 0.608, sd 0.133)** → **0.614, 50% [0.517, 0.705], 90% [0.379, 0.818]**.

### 4.6 Combination (DRC)

400 000 Monte-Carlo draws, seed 20260922. ρ_d as in §4.3. For cases, the three routes were
averaged on the logit scale with weights **0.36 (D1, cumulative CFR identity) / 0.24 (D1b,
window-decomposed) / 0.40 (D4, analogue prior)** — i.e. the outbreak-specific CFR route keeps
its total weight of 0.60, split 60/40 between the cumulative and window forms — plus a
logit-normal structural shock (sd **widened 0.178 → 0.182**) for benchmark / delay-pmf / model
choice and the D3 widening; clipped at ≤ 0.97.

| Signal | median | 50% | 90% |
|---|---|---|---|
| p_obs cumulative (M1) | 0.502 | 0.467 – 0.537 | 0.416 – 0.587 |
| p_bench (BDBV, complete ascertainment) | 0.388 | 0.339 – 0.440 | 0.271 – 0.515 |
| D1 CFR-ratio ρ_c | 0.583 | 0.489 – 0.687 | 0.372 – 0.856 |
| D1b window-decomposed ρ_c | 0.574 | 0.483 – 0.669 | 0.368 – 0.811 |
| D4 analogue ρ_c | 0.614 | 0.517 – 0.705 | 0.379 – 0.818 |
| **Combined ρ_c** | **0.598** | **0.522 – 0.676** | **0.418 – 0.793** |
| **ρ_d** | **0.765** | **0.700 – 0.821** | **0.597 – 0.888** |

**Why the shock widened.** Four things opened and one closed. *Opened:* the funnel
re-congestion (§4.4); the incremental-CFR direction, now a two-week pattern with three
irreconcilable readings; κ̂'s reversal; and the back-calculation's widened θ range. *Also
opened, and structural:* M6 and B3f between them identify two biases running in **opposite**
directions — detected-case CFRs are biased high as estimates of the complete-ascertainment CFR
(pushes p_bench and hence ρ_c down), while diagnostic delay genuinely raises outbreak CFR
(pushes the appropriate p_bench for *this* outbreak, and hence ρ_c, up). A point estimate
cannot separate them; a wider band is the honest representation. *Closed:* the mirror overtook
the previously-provisional rows without revising them, retiring the column-garbling worry for
cases and deaths.

**Non-circular cross-check.** Inverting the CFR identity through the *analogue* prior gives an
independent read on deaths: ρ_d = ρ_c^D4 × p_obs/p_bench → median **0.784**, against the D2
mechanistic build of **0.765**. Two routes built from disjoint evidence (D2 from probable-death
shares, the SDB swabbing rate and community-death benchmarks; D4 from external reporting-rate
studies propagated through this outbreak's own CFR) agree to within **0.019** — tighter than
last run's 0.026, and well inside ρ_d's 50% interval. ρ_d in the CSV comes from **D2 alone**,
so the primary path is not circular.

**Sensitivity (from `underreporting_run/mc_2026-09-22.py`):**

| Lever | Values → combined DRC ρ_c |
|---|---|
| p_bench | **0.248 (B3f, new) → 0.469**; 0.300 → 0.519; 0.328 (B3d) → **0.544**; 0.350 → 0.564; **0.390 → 0.601**; 0.410 (case-weighted pool) → **0.619**; 0.450 → 0.656; 0.500 → 0.704 |
| p_obs | 0.460 → **0.612**; 0.4823 (crude) → **0.602**; **0.5020 → 0.598**; 0.530 → **0.569**; 0.560 → **0.554** |
| D4 mean | 0.500 → **0.552**; 0.550 → 0.573; **0.608 → 0.598**; 0.650 → 0.617; 0.700 → **0.642** |
| D1 vs D1b weight (total 0.60) | 0.60/0.00 → **0.601**; 0.48/0.12 → 0.599; **0.36/0.24 → 0.598**; 0.24/0.36 → 0.597; 0.00/0.60 → **0.594** |
| **anchor choice** | 09-16 mirror (p_obs 0.5020) → **0.598**; 09-17 provisional (0.5017) → **0.599**; 09-18 provisional (0.5017) → **0.599** |
| confirmed/known → ρ_d | 0.820 → **0.712**; **0.878 → 0.765**; 0.930 → **0.813** |
| known/true → ρ_d | 0.800 → **0.707**; **0.862 → 0.765**; 0.910 → **0.810** |

Note the new bottom row of the p_bench grid: if B3f's 0.248 were adopted as the benchmark
outright, DRC case ρ_c would fall to **0.469** (factor 2.13). It is not adopted — it is one
pooled estimate from one Uganda-only study whose BDBV arm rests on a single outbreak, and it is
contradicted by the case-weighted pool of the two primary investigations — but it is now inside
the supported range and is the main reason p_bench's spread widened.

**Implied corrected totals (context only, not an output):** true cases ≈ **12 500**
(90% 9 430–17 872) vs 7475 reported; true deaths ≈ **4 712** (90% 4 059–6 039) vs 3605
reported — i.e. roughly **5 000 unascertained cases and 1 100 unascertained deaths**. Implied
*true* crude CFR ≈ **0.383** (median of the ratio) against a reported crude 0.4823 — and
0.383 × (0.5020/0.4823) = **0.399**, close to p_bench 0.390. The residual 0.009 gap is
expected: the combined ρ_c blends the D1/D1b routes (weight 0.60) with the D4 analogue prior
(0.40), and a median of ratios is not the ratio of medians.

---

## 5. Uganda

**Deliberately HELD, unchanged, at the previous run's parameterisation for the fifth week.**
The Uganda inputs are **byte-identical** to the last four runs:
`numerical_data_uganda_cases.csv` and `numerical_data_uganda_numerical_values.csv` are
unchanged, and the only change anywhere in the Uganda folder is the metadata string
`dashboard_updated_relative`, "Updated 49 days ago" → "Updated 56 days ago".
**Elapsed time is not evidence about this quantity.** The target is a *permanent,
May–June-phase* undercount — mild cases that never presented while transmission was live — of
a ledger frozen at the 2026-07-28 anchor. Seven more days of a stale dashboard neither adds
nor removes any of those cases. Both the mean and the sd are therefore held; the weekly
elapsed-time ratchet the 2026-08-18 run correctly stopped is not restarted.

The printed medians differ from last week's file by at most **0.001** in one place
(cases `median` 0.899 → 0.900, `lo50` 0.833 → 0.834, `lo90` 0.709 → 0.710). That is
**Monte-Carlo noise from the new seed** (20260915 → 20260922), not a revision — the parameters
are identical, and the self-check asserts every Uganda quantile is within one unit in the last
printed place of the previous file.

### 5.1 Cases

* **The CFR route points the opposite way and is therefore not used as a multiplier.** All 20
  confirmed cases have resolved outcomes (18 recoveries + 2 deaths), so no delay adjustment is
  needed: **p_obs = 2/20 = 0.100** (Clopper–Pearson 95% CI **0.012–0.317**). Against
  p_bench = 0.390 the ratio p_bench/p_obs = 3.9, and it stays above 1 even at the upper CI
  bound (0.390/0.317 = **1.23**). Uganda's CFR is also far below the 40% among acute-confirmed
  BDBV cases in Uganda 2007 (B3b), the 33.6% for the whole 2007 outbreak (B3a), the 32.8%
  species pooled estimate (B3d) and even the new 24.8% (B3f). **M6 sharpens the reading:**
  Lipsitch's point is that a *severity-selected* ledger shows a CFR *above* the population
  value. Uganda's sits far below every BDBV benchmark, which is the signature of a ledger that
  is **not** severity-selected — it captured mild cases and/or treated early. The identity
  therefore provides **no evidence of case under-ascertainment** and is used as a qualitative
  upward signal only. With 2 deaths the binomial noise is large, which is why it is not a
  multiplier.
* **Surveillance-performance signals (all in-repo):** 594/604 alerts verified (**98.3%**);
  821/831 contacts completed 21-day follow-up (**98.8%**); 0 active contacts; 0 current
  admissions; **3525 persons tested = 176 per confirmed case**; 5465 travellers screened;
  15 imported / 5 locally acquired.
* **Offsetting negatives.** (i) The dashboard has now been static for **56 days**, so "no new
  cases" and "no new updates" remain observationally indistinguishable. (ii) DRC-side
  importation pressure remains material — ~76 confirmed cases/day across a border over which
  the repository's own mobility description records **4 357 mean daily passengers** entering
  Uganda through seven points of entry — into a country where 15 of 20 cases were imported from
  a setting whose own case ascertainment is ~0.60. (Note this bears on *future* risk, not on
  the ascertainment of the 2026-07-28 ledger.)
* **Residual risk:** mild or self-resolving cases that never presented would not show up in any
  of these metrics; B9 found unrecognised symptomatic EVD equal to 6% of a well-followed
  household-contact cohort.
* → **ρ_c ~ Beta(mean 0.880, sd 0.087)** → **median 0.900, 50% [0.834, 0.947],
  90% [0.710, 0.984]**. Deliberately **not** 1.0: near-perfect metrics constrain but do not
  prove complete ascertainment, and a dashboard frozen for eight weeks is not the same as an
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

* **Deaths are better ascertained than cases in both countries** (DRC 0.765 vs 0.598; Uganda
  0.922 vs 0.900). A death is a salient, alert-generating, burial-team-visible event actively
  sought by post-mortem swabbing — B13 measures that swabbing at **93.6%** completion in a
  mature DRC response — whereas a mild or atypical case that recovers at home never enters the
  system (B9). The elevated delay-adjusted CFR in DRC (0.5020 against a 0.390 benchmark) **is**
  the arithmetic footprint of that asymmetry: the D1 identity forces
  ρ_d/ρ_c = p_obs/p_bench = 0.5020/0.390 = **1.287**, which is not an assumption but a
  measurement from this outbreak's own ledger. The *realised* median ratio in the CSV is
  slightly smaller, 0.765/0.598 = **1.279**, because the combined ρ_c blends the CFR routes
  (total weight 0.60) with the D4 analogue prior (0.40) and a structural shock, and a median of
  ratios is not the ratio of medians. In Gibbons' (M5) terms the two metrics fail at different
  levels of the surveillance pyramid: cases are lost mainly to **under-ascertainment** (people
  who "do not seek healthcare" — mild illness, distrust, access, insecure zones), deaths mainly
  to **underreporting** (the system knows of the death but never swabs it — community death,
  burial before sampling, the confirmed-only ledger definition of B5).
* **DRC is far worse ascertained than Uganda** on both metrics: ~76 confirmed cases/day into a
  system with ~3.4 pending investigations per confirmed case and a suspect-isolation census
  worth **11.9 days** of confirmations and rising, ~68% of EVD deaths occurring outside ETCs,
  unsafe burials, insecure/M23-affected zones (B13's insecurity OR 1.73 for burial failure), a
  confirmed-only death ledger that structurally omits unswabbed deaths, a contact-tracing arm
  that even in a better-resourced DRC outbreak found only ~48% of transmission-relevant cases
  (B8b), and visible harmonisation batches. Uganda has 20 cumulative cases, 176 tests per case,
  98%+ alert verification and contact follow-up, and no case for 93 days.
* **Uganda's death gap is narrower than its case gap at the median but wider in the tail**,
  driven purely by small-number granularity (2 deaths).
* **DRC's case interval is much wider than its death interval** (90% width 0.375 vs 0.291),
  because the case estimate carries the p_bench and delay-pmf uncertainty on top of everything
  the death estimate carries. Both widened slightly this week (§8).

---

## 7. Main uncertainties

1. **p_bench (BDBV expected CFR) remains the single most influential assumption** for DRC
   cases, and its supported range got **wider** this week, not narrower. Applied benchmark:
   **Beta(0.390, sd 0.074)**, built from the case-weighted pool of the two primary BDBV
   investigations (**73/178 = 41.0%**; B3a 39/116 = 33.6%, B3c 34/62 = 54.8%), shaded down
   towards now **three** species-specific meta-analytic pools (**B3d 32.8%, 95% CI 25.8–40.2**;
   **B3e 34%**; **B3f 24.8%, 95% CI 18.2–32.1 — new and the lowest yet**), cross-checked
   against B3b's confirmed-only 17/43 = 39.5% and B3c's in-ETC 50.0%, and spanning CEPI's
   0.30–0.50 (B2). The whole range now moves ρ_c from **0.469** (p_bench 0.248) to 0.704
   (p_bench 0.50). Direction of residual bias is genuinely **two-sided** for the first time:
   M6 says every benchmark, measured on detected cases, leans **high** as an estimate of the
   complete-ascertainment CFR (so true ρ_c could be **lower**); B3f says diagnostic delay
   raises outbreak CFR by ≈3.8 points per day, so a large, delayed, insecure-zone outbreak may
   have a genuinely higher true CFR than the historical pooled value (so true ρ_c could be
   **higher**).
2. **The incremental CFR has been below the cumulative crude for two consecutive weeks, and
   the direction is unresolved.** 0.462 then 0.480 week-on-week; 7-day 0.480 and 14-day 0.470
   against a crude of 0.4823; the newest 4-week window's p_obs,w is the lowest of the four at
   0.4888. Three readings remain compatible — improving case ascertainment, a genuinely falling
   true CFR, or deteriorating death ascertainment — and the simultaneous 15% fall in the death
   rate is consistent with all three. Last run dismissed a one-week version of this as noise
   and was right to; two weeks is not one, so it is carried as an open direction rather than
   dismissed **or** banked.
3. **The confirmation funnel re-congested, falsifying last run's "equilibrium" reading.**
   iso/rate rose monotonically 10.00 → 11.08 → 11.17 → 11.60 → **11.89 d** on every observed
   day since the last anchor, with the isolation census setting a new series high (938) while
   confirmations fell 9%. Two parameters narrowed last week on the equilibrium premise are
   widened back. How much of the congestion is recoverable backfill (out of scope) versus
   permanently lost suspects (in scope) is not observable from the aggregate.
4. **Between-district heterogeneity is still the largest thing the data cannot resolve**, but
   the analogue evidence is **less adverse** than last run claimed: B6's districts all reached
   ≥0.83 by 30 March 2015, with the capital at 0.96 by 5 January while Bombali and Bo were
   still "close to their initial values" — a ≈3-month lag, not a permanent floor. A national
   ρ_c of 0.60 is still equally consistent with a uniform 0.60 and with 0.80/0.40 across served
   and insecure zones, and the repository holds no sub-national breakdown.
5. **Delay pmfs are Zaire-ebolavirus, West-Africa 2014 parameters (B1)** applied to a
   report-date (not onset-date) series for a different species in a different health system.
   The free-delay back-calculation's θ range **widened** to 0.459–0.525, and its four most
   recent windows return delay means of 23–25 days — a symptom of the delay being weakly
   identified when incidence is flat, not a clinical finding. Sensitivity: p_obs = 0.46 →
   ρ_c **0.612**; 0.5020 → **0.598**; 0.53 → **0.569**; 0.56 → **0.554**.
6. **The known/true death fraction for DRC has no in-repo measurement.** It rests on the
   qualitative two-thirds-community-deaths benchmark (B10), the probable-death shares from
   B4/B3a+b/B3c, and B13's evidence of a broad alert net, with a deliberately wide
   Beta(0.862, 0.075). This week's isolation-census high argued for a nudge up and the
   simultaneous fall in confirmations argued against; the ambiguity blocked it. Sensitivity:
   known/true = 0.80 → ρ_d **0.707**; 0.862 → **0.765**; 0.91 → **0.810**. On the *other* leg:
   confirmed/known = 0.82 → ρ_d **0.712**; 0.878 → **0.765**; 0.93 → **0.813**.
7. **B13 is from a different virus, outbreak and scale.** Its 93.6% swab-completion rate is
   measured on community deaths that *reached* the SDB system, in Zaire-ebolavirus North Kivu
   at ~3.3 deaths/day. It says nothing about deaths that never alert, and its own caveats —
   only 61% of SDBs "successful", ~13% of alerts meeting non-acceptance, and insecurity events
   at an odds ratio of 1.73 (95% CI 1.47–2.03) for burial failure — are why confirmed/known is
   set at 0.878 rather than at the 0.93–0.94 the headline numbers suggest.
8. **Definition of "true cases".** The target is *symptomatic* BDBV disease meeting the case
   definition. Asymptomatic / paucisymptomatic infection (B11: 3.3% seroprevalence in
   symptom-free contacts; B9: 115 of 1909 contacts, 6%) is deliberately excluded; including it
   would push both countries' case reporting rates lower.
9. **Backfill vs permanent undercount are entangled in this ledger, and more so this week.**
   The 07-22 step (+369 cases / +236 deaths, batch CFR 0.640), the congesting funnel, and the
   rising isolation census all show suspects and deaths in transit through the system. The
   medians may be conservative if part of the current congestion resolves into confirmations
   that this nowcast has already treated as "true but unreported", and optimistic if part of it
   never resolves at all.
10. **The D4 analogue prior mean (0.608) is a judgement call** anchored on studies from other
    outbreaks and other species. Sensitivity: D4 mean 0.50 → combined ρ_c **0.552**; 0.608 →
    **0.598**; 0.70 → **0.642**.
11. **No capture–recapture and no transmission-chain estimator is possible on the 2026 data**
    (§4.4): the repository holds aggregate national series only, with no line list, no second
    overlapping list, and no infector-attribution records. B8, B8b and M3 therefore enter as
    external priors, not as estimators applied to this outbreak.
12. **The window-decomposed route (D1b) is a robustness check, not a lever**, and its window
    edges move with the anchor, so individual `p_obs,w` values are not comparable week to week.
    It changes the combined median by ≤ 0.007 at any weight from 0 to 0.60 (§4.6), because the
    first window's ρ_c,w clips at 1.0 — its p_obs,w of 0.310 is *below* p_bench, which is itself
    implausible for the earliest phase of an EVD outbreak and more likely reflects deaths
    lagging fast case growth even after delay adjustment.
13. **Uganda's 2-death denominator** makes ρ_d fundamentally discrete; the continuous
    distribution used here smooths it. Uganda's `cfr_missed` (0.20) and `p_found` (0.55) priors
    are assumptions with no in-repo evidence. And **Uganda's dashboard has not advanced its
    as-of date since 2026-07-28**, its own metadata saying it was last updated 56 days before
    the scrape. Interpreted as a genuine plateau (consistent with 0 active contacts, 0
    admissions and all outcomes resolved), but a stalled dashboard would look identical.
14. **Source-verification instability is itself an uncertainty, and it recurred again.**
    Re-fetching every benchmark this run produced: B3a's negative count returned as **77** for
    a second run (42+74+77 = 193 ≠ 192, so the published breakdown is internally inconsistent
    and the 2026-09-08 run's "correction" to 76 stays withdrawn); B13's non-acceptance figure
    returned as "13% of SDB responses" where last run it returned "12.5% (1,754/14,035)", and
    its confirmed-case SDB success rate as 91% where last run returned 90.5%; B6's temporal
    statement returned in a materially **less** adverse form than last run's fetch (§8); B3d's
    ScienceDirect page returned HTTP 403 and had to be verified through the search index; and
    B3f's underlying case/death extraction for the 2007 BDBV outbreak returned inconsistently
    across two fetches while its pooled 24.8% (95% CI 18.2–32.1) returned consistently. B1
    returned "68.6 to 72.8" for the second run running, and B8b returned 913 for the third.
    None changes a median materially, but it argues for treating any single quoted benchmark
    digit as provisional — and, this week, for treating last run's confident adverse reading of
    B6 as one of them.
15. **The DRC anchor is 6 days before `forecast_date` and Uganda's is 56 days before.** These
    are present-state estimates keyed to those anchors, not to 2026-09-22. Two further days of
    DRC data (09-17, 09-18) exist in the repository but lack the recovered and isolation
    columns two of the six signals need; using them would move ρ_c by +0.001.
16. **An external current-outbreak underreporting estimate exists and was deliberately not
    used.** A search-engine summary volunteered one while benchmarks were being re-verified. It
    was not opened, not verified against a primary source, and is not incorporated, because the
    data discipline for this task requires every outbreak figure to trace to an in-repo file.
    Readers comparing this nowcast against external commentary should know that such
    commentary exists and may be materially more pessimistic on the case side; this document
    cannot adjudicate it without violating its own sourcing rule.

---

## 8. Material revisions vs the 2026-09-15 run

| Quantity | 2026-09-15 | 2026-09-22 | Why |
|---|---|---|---|
| DRC anchor | 2026-09-10 (7022 / 3398 / 1671 / iso 837) | **2026-09-16 (7475 / 3605 / 1798 / iso 905)** | The authoritative mirror advanced six days and carries every indicator labelled through 09-16 |
| **Anchor-tier rationale** | "The scrape layer may be garbling columns" | **Narrowed to "the scrape layer's *recovered* column is unreliable; two of six signals do not exist on 09-17/09-18"** | The mirror overtook 09-11/09-12 **without revising them**, retiring the generic garbling worry for cases/deaths; but the 09-17 scrape emitted `recovered = 7` again — the identical bogus value 09-12 emitted, rejected by the pipeline both times |
| Prior-anchor stability | 4 of 4 at 2026-09-05 | **4 of 4 at 2026-09-10 still unchanged**; 09-11 and 09-12 also unchanged under the mirror | Sections (0b)/(0c) of the deconv script |
| DRC incidence read | "Flat: 83.7 / 82.8 / 78.4 / 82.0; DEATHS re-accelerated 38.7 → 43.3/d" | **Still flat: 76.1 / 80.9 / 80.0 / 78.0. DEATHS now decelerating cleanly, 36.6 < 38.1 < 39.0, back to the lowest rolling 7-day level seen since mid-July (tying 2026-08-28)** | The death re-acceleration did not persist; the case side remains oscillation, not trend |
| **Incremental CFR** | "Rebounded to 0.517; the dip was one-week noise" | **Fell back to 0.480 (7 d) and 0.470 (14 d), BOTH below the crude 0.4823 — a SECOND consecutive sub-crude week** | Carried as an open direction, not banked. Last run's "don't move on one week" lesson is honoured and applied symmetrically |
| Confirmation funnel | "Stable at 9.60–10.00 d — in equilibrium" | **RE-CONGESTED: 10.00 → 11.08 → 11.17 → 11.60 → 11.89 d, monotone, highest since the 08-28 peak; census set a NEW series high of 938** | The equilibrium premise is falsified. Both parameters narrowed on it are widened back |
| **New method** | M5 (Gibbons surveillance pyramid) | **M6: Lipsitch et al., *PLOS NTD* 2015;9(7):e0003846.** Verbatim on the two CFR biases and on detected-case CFR exceeding population CFR | Formalises what the D1 identity measures (preferential ascertainment of severe cases) and what M1 corrects (delay), and implies every historical benchmark leans high |
| **New benchmark** | — | **B3f: Paasi et al., *J Epidemiol Glob Health* 2025;15(1):130.** Uganda 2000–2023, seven outbreaks: pooled CFR 45.4% (26.2–65.2); **BDBV 24.8%**; diagnostic delay β = 0.142/day (p = 0.025), ≈ +3.8 pp/day | Supplies BOTH a third, lowest species-specific pooled BDBV CFR (downward on p_bench) AND a mechanism for this outbreak's true CFR being genuinely higher (upward). Net: mean held, spread widened |
| **Source correction** | B6 read as "Bombali and Bo remained near their initial low values as late as January 2015" — treated as strongly adverse, and the stated reason D4 was not nudged up | **PARTIALLY WITHDRAWN.** This run's fetch: "by March 30, 2015, reporting rates in all districts were estimated to be at or above [0.83]"; the capital reached 0.96 by **5 January**, with Bombali and Bo "close to their initial values" **at that date**. The rural lag was ≈3 months, not permanent | Last run's adverse reading overstated the case. This is mild upward pressure on D4 — offset by the newly congested funnel, so D4 is held |
| **New verbatim details** | — | **B3c: "CFR of ETC cases (all confirmed) was 50.0%". B5: DRC's CONFIRMED class has three criteria (RT-PCR, IgM, "a positive laboratory result"), not one** | The ETC figure is a complete-ascertainment cross-check on p_bench; the broader confirmed class is mildly favourable for confirmed/known |
| DRC p_obs | 0.5066 (logit sd 0.204) | **0.5020 (logit sd WIDENED to 0.210)** | Nishiura 0.5066 → 0.5020; the expanding-window series has now DECLINED three readings running (0.5084 → 0.5056 → 0.5020), which is drift, not a plateau; the back-calc θ range widened 0.511–0.531 → 0.459–0.525 with the recent windows weakly identified; κ̂ REVERSED 0.556 → 0.549 |
| DRC p_bench | 0.390 (sd 0.068) | **mean HELD 0.390, sd WIDENED to 0.074** | One new downward data point (B3f 0.248, below the old 5th percentile) and one new upward mechanism (B3f's delay→CFR coefficient, reinforced by M6). Same centre, wider spread |
| DRC ρ_d | 0.764 | **0.765** | Both Beta legs HELD (favourable: death load −15%, D/(D+R) down, resolved share up a 7th week, B5's broader confirmed class; adverse: κ̂ reversed, resolved-share rise stalled, funnel congested). Shock widened back 0.098 → **0.100**. The +0.001 is Monte-Carlo noise, not a nudge |
| DRC ρ_c | 0.597 | **0.598** | Three near-cancelling moves: a lower p_obs pushes up (+0.9% on the identity), a larger window-decomposition penalty pushes down (2.1% → 3.5%), wider shocks push the median very slightly. 90% interval widened 0.360 → **0.375** |
| DRC D4 | held 0.608 (sd 0.133) | **held 0.608 (sd 0.133)** | The B6 withdrawal is upward; the funnel re-congestion is downward; the epidemic is still not declining |
| D3 case shock sd | 0.178 | **0.182** (widened) | Four things opened (funnel, two-week CFR ambiguity, κ̂ reversal, back-calc spread) plus the newly identified two-sided benchmark bias (M6 vs B3f); one closed (mirror confirmed the provisional rows) |
| Uganda ρ_c, ρ_d | med 0.899; med 0.922 | **held: med 0.900; med 0.922** | Inputs byte-identical for a fifth week; only `dashboard_updated_relative` changed (49 → 56 days). The 0.001 differences are new-seed Monte-Carlo noise |

Direction of travel: **both DRC medians are unchanged to within Monte-Carlo noise, and both
intervals are wider.** The case factor moved 1.68 → **1.67** and the death factor stayed at
**1.31**. The honest summary of the week is that the *point* estimate learned almost nothing
while the *uncertainty* learned quite a lot: the funnel stopped being in equilibrium, the CFR
excess kept easing for a second week without resolving why, a new benchmark widened the
plausible range of p_bench at both ends, and last run's most confident adverse literature
reading turned out to be an overstatement. Four parameters that were narrowed or hardened in
the last two runs have been widened or held. A run that reported a tidier answer this week
would have been reporting its own priors.

---

## 9. Self-check

`…/scratchpad/underreporting_run/selfcheck_2026-09-22.py` — **348/348 checks pass** (exit 0):

* header matches the schema exactly and contains **no `horizon` / `days_from_anchor` column**;
  12 rows, 6 per country, 3 per country × metric, 4 per quantity; `forecast_date = 2026-09-22`
  and the correct per-country anchor on every row; no duplicate country × metric × quantity;
  and the header, row **count** and country/metric/quantity **row order** are asserted
  identical to `forecasts/underreporting/2026-09-15_full.csv`;
* `reporting_rate ∈ (0,1]` with no median at 1.0; `underreporting_rate ∈ [0,1)`;
  `underreporting_factor ≥ 1` on every row;
* `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 12 rows;
* cross-quantity coherence for all four country × metric pairs: `underreporting_rate = 1 −
  reporting_rate` to ≤ 5e-4 and `underreporting_factor = 1/reporting_rate` to ≤ 5e-3, **with
  the tails flipped** (lo50 ↔ hi50, lo90 ↔ hi90);
* rates printed to exactly 3 dp and factors to exactly 2 dp;
* substantive orderings: deaths better ascertained than cases within each country; DRC worse
  than Uganda on both metrics; DRC's case 90% interval genuinely wide (0.375 > 0.25), wider
  than its death interval (0.291) and **not narrower than last run's**; Uganda's death left
  tail fatter than its case left tail; every median within 0.02 of last run's;
* **both anchors re-derived straight from `data/processed/`** — DRC 2026-09-16 = 7475 / 3605 /
  1798 / iso 905 with crude CFR 0.4823, resolved share 0.7228, naive resolved CFR 0.6672,
  u_T 0.9608 and p_obs 0.5020, each cross-checked against
  `metadata['github']['files'][*]['latest_date']` and `['latest_value']` and asserted **not**
  to be a fallback-supplied date; Uganda 2026-07-28 = 20 / 2 / 18 recoveries / 3525 tested /
  604 alerts / 594 verified / 831 contacts / 821 completed / 0 active contacts / 0 admissions /
  15 imported / 5 local, with 18 + 2 = 20 confirming full outcome resolution and the last new
  case on 2026-06-21, **93** days before `forecast_date` and 37 before the anchor;
* **the two-tier provenance is asserted end to end**: 2026-09-17 and 2026-09-18 are asserted to
  be fallback (scrape-layer) rows carrying 7541/3639 and 7614/3676; the newest fallback entry
  is asserted to be SitRep **n°127** dated 2026-09-18; the 09-17 scrape's claimed
  `national_cumulative_recovered_cases == "7"` is asserted present in the metadata and
  **absent** from the combined CSV; and the anchor choice is asserted immaterial (p_obs within
  0.005 at both provisional dates);
* the **previous run's anchor** (2026-09-10 = 7022 / 3398 / 1671 / iso 837) and the two rows it
  declined to anchor on (09-11 = 7113/3437, 09-12 = 7200/3475) are asserted still carried
  unrevised;
* all three cumulative series asserted monotone; the two `parser_preferred_dates` asserted to
  carry the INSP values (08-08 cases 4294, 08-25 deaths 2744) rather than the mirror's;
* the diagnostics quoted in §4: case rates 76.1 / 80.9 / 80.0 / 78.0 and death rates
  36.6 / 38.1 / 39.0 / 38.9 per day; the death side asserted **monotonically decelerating**
  (7 d < 14 d < 21 d) and below last run's 43.3/d; the 7- and 14-day incremental CFRs (0.480,
  0.470) asserted **below** the cumulative crude; the expanding-window cCFR asserted
  **strictly declining** across 0.5084 → 0.5056 → 0.5020; the funnel ratio asserted
  **monotonically rising** across 10.00 → 11.08 → 11.17 → 11.60 → 11.89 d; the isolation census
  asserted to have set a series high of 938 on 2026-09-14 and to stand above the prior anchor's
  837; and all three suspected-case indicators asserted dark for 49 / 49 / 73 days;
* the window decomposition re-derived (recombined 0.7495 vs cumulative form 0.7769, a 3.53%
  penalty), the D1 identity ratio p_obs/p_bench = 0.5020/0.390 = 1.287, the realised
  ρ_d/ρ_c = 1.279, the BDBV case-weighted pool 73/178 = 0.410 with p_bench asserted to sit
  between the meta-analytic 0.328 and that pool, B3b's 17/43 = 0.395, B3a's 39/116, B3c's
  34/62, and B4's (2299−158)/2299 = 0.931;
* **the Uganda hold is asserted to be a real hold** — every Uganda `reporting_rate` quantile is
  asserted within one unit in the last printed place of the 2026-09-15 file, and every Uganda
  input field is asserted unchanged, with only `dashboard_updated_relative` allowed to read
  "Updated 56 days ago";
* the implied corrected totals quoted in §4.6 and §5.2 re-derived from the CSV medians;
* **every other number quoted in this document re-derived from the repository**: the four
  window ΔC values (1030 / 1750 / 2385 / 2185) summing to 7350 and their four `p_obs,w`
  (0.3103 / 0.6534 / 0.5080 / 0.4888) and clipped ratios (1.000 / 0.597 / 0.768 / 0.798);
  the week-on-week incremental CFRs 0.522 → 0.462 → 0.480; the 21- and 28-day incremental
  CFRs (0.487, 0.498) asserted **above** the crude while the 7- and 14-day ones are below;
  the resolved-share rise of exactly +0.0009; the load ratios (~11× on deaths, ~15× on
  cases, against 2299/694 and 3481/694 per day); the 2026-07-22 harmonisation batch CFR of
  0.640; the 3.37 pending investigations per confirmed case; B13's 11 469/12 260 = 93.6%;
  Uganda's 98.3% / 98.8% completion rates; the 119 report rows; and — the two claims that
  a first pass of this document got **wrong** and that the self-check caught — that the
  anchor's 7-day death rate of 36.57/day **ties** rather than beats an earlier rolling
  value (2026-08-28) and that a rolling 7-day case rate at or below the anchor's was last
  seen on 2026-08-31 (75.7/day). Both sentences were corrected before publication;
* the seven in-repo cross-border passenger figures quoted in §1.1/§4.4/§5.1 asserted present
  verbatim in `README_bdbv2026_mobility_data.md` and asserted to sum to 4 357 daily /
  30 500 weekly.

`underreporting_rate` and `underreporting_factor` are computed from the **rounded**
`reporting_rate` quantiles with the tails flipped, so the three rows agree exactly at the
printed precision.
