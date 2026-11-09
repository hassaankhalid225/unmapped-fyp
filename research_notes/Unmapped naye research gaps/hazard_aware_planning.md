# Hazard-aware tourist trip planning for Pakistan's mountain regions: is there a publishable gap?

Evidence labels used below:
- **[Full]**: the page or abstract was opened and read through a fetch tool (fetches are model-summarised, so check exact numbers before citing them).
- **[Snippet]**: seen only in search-result text; the paper itself was not opened.
- **[Absence]**: the claim rests only on searches returning nothing. This is not proof. No Google Scholar, Scopus, IEEE Xplore or ISCRAM proceedings search was possible with direct database access.

## What 2024-2026 work addresses risk-aware or robust orienteering, tourist trip design, stochastic travel times, or evacuation-aware itineraries? Is any of it on mountains or hazards?

### Takeaway
Uncertainty-aware orienteering is a mature field, but its uncertainty is mostly delay, queueing, or abstract node hazard. In the searches run, nothing combined a tourist itinerary, a time-varying road-closure or natural-hazard signal, and a mountain setting.

### Cited Findings
- **Older foundation.** Lau et al. (2012) define a dynamic stochastic orienteering problem with time-dependent travel times and a risk-sensitive criterion; the uncertainty is travel and queueing time, not closures. [Snippet] — [arXiv 1210.4874](https://arxiv.org/pdf/1210.4874)
- **Time-dependent plus stochastic travel times with time windows** (Verbeeck, Vansteenwegen, Aghezzaf). [Snippet] — [KU Leuven](https://lirias.kuleuven.be/bitstream/123456789/546822/1//TD_OPSWTW_accepted+for+Lirias.pdf)
- **Two-stage robust orienteering** with stochastic weights. [Snippet] — [arXiv 1701.00090](https://arxiv.org/pdf/1701.00090)
- **Hazardous Orienteering Problem** (Santini and Archetti, 2023): some customers carry a time-dependent failure rate, and failure loses the route's profit. Risk is on nodes and is a loss model, not a closure model. [Snippet] — [Networks](https://onlinelibrary.wiley.com/doi/full/10.1002/net.22129)
- **Hazardous Team Orienteering Problem** (2026), the multi-vehicle extension. **This is the name collision to watch: do not call the project "hazardous orienteering".** [Snippet; publisher page redirected to login] — [Springer](https://link.springer.com/article/10.1007/s10288-026-00625-2)
- **Chance-constrained stochastic orienteering** meets a deadline at a set confidence level, mainly in robotics. [Snippet] — [IEEE](https://ieeexplore.ieee.org/document/9636104/)
- **December 2025 orienteering survey** reportedly mentions a robust variant covering road condition uncertainty via graph transformation, and a multiple-plan approach that keeps a pool of backup routes. **Must be read by the team**: the PDF could not be parsed here, so which paper handles road conditions is unknown. [Snippet] — [arXiv 2512.16865](https://arxiv.org/pdf/2512.16865)
- **Tourist trip design review**: orienteering is the most-used model for personalised itineraries. [Snippet] — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S2214716022000069)
- **UTP-Bench (2026)** is the closest LLM-planner competitor: 1,000 queries, 504 Indian cities, transit delay and crowd uncertainty from historical aggregates. It does not model weather, closures, hazards or safety, mentions weather disruption only in passing, and does not replay specific events. [Full, first 100k of 149k characters] — [arXiv 2609.02421](https://arxiv.org/html/2609.02421v1)
- **TravelBench (Dec 2025)** includes weather tools and unsolvable requests; it does not appear to treat hazards as a safety category. [Snippet] — [arXiv 2512.22673](https://arxiv.org/html/2512.22673v1)
- **Tourist evacuation route recommendation** with a GNN considers preferences and scenic-spot carrying capacity. It handles evacuation at a site, not trip design. [Snippet] — [PMC10567695](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10567695/)
- **GNNs for travel distance under probabilistic hazards** estimate evacuation time to shelters in flood networks (Manhattan, Hillsborough); no tourists. [Snippet] — [arXiv 2501.09803](https://arxiv.org/pdf/2501.09803)
- **Skitourenguru RiskCheck** scores a user-drawn route against avalanche forecasts. This is the nearest mountain route-risk product, but it scores a given route and does not build an itinerary. [Snippet, secondary summary of an ISSW 2024 paper] — [Utah Avalanche Center](https://utahavalanchecenter.org/blog/88229)
- **Mountain hazard ML is susceptibility mapping, not trip planning**: Kanas scenic corridor avalanche susceptibility ([Applied Sciences 2025](https://www.mdpi.com/2076-3417/15/21/11631), [Snippet]); mountain highway landslide susceptibility ([Scientific Reports 2025](https://www.nature.com/articles/s41598-025-08774-w), [Snippet]).

### Inferences
- The field has a clear slot: **closure risk on edges that varies with forecast time, plus a penalty for being stranded**, rather than expected lateness.
- Mountain tourism valleys tend to depend on one access road (the 2022 Swat stranding below shows this). That makes "can the tourist still get out?" a different constraint from "will the tourist arrive late?". This is the most defensible modelling novelty, but it is my reasoning, not a published finding.

### Gaps
- The 2512.16865 survey's road-condition citation was not resolved.
- Elsevier journals (EJOR, Tourism Management, Computers and OR) could not be searched directly. A title and abstract search there is required before any novelty claim.

## What happened in Murree (January 2022) and the Swat and KP floods (2022, June 2025, 2025 monsoon, Buner), and what do inquiries say about warnings and tourists?

### Takeaway
The inquiries repeatedly report that a warning existed but did not reach travellers in usable form. Each event, however, failed differently, so a single road-closure model would not have covered all of them.

### Cited Findings
**Murree, 7-8 January 2022**
- Deaths: 22 in most reports, nine of them children ([Aaj](https://english.aaj.tv/news/30276261) [Full]). The Reuters report carries both 22 and 23 without explanation ([Arab News](https://arabnews.pk/node/2009271) [Full]). Earlier reports said 21 ([Al Jazeera](https://www.aljazeera.com/news/2022/1/8/cold-kills-16-stuck-in-cars-in-heavy-snow-at-pakistan-resort) [Snippet]).
- Cause of death: reported as likely carbon monoxide poisoning in stranded vehicles — [Arab News](https://arabnews.pk/node/2009271) [Full].
- Warnings: disaster officials had clear blizzard warnings but did not share them publicly; the public was not told to avoid travel; forecasts were discussed in official WhatsApp groups too late to prepare — [Arab News](https://arabnews.pk/node/2009271) [Full].
- PMD forecast heavy snowfall for 6-9 January, and the report called its traffic implications unambiguous; no do-not-travel notice was issued before 7 January. The report recommended an early warning system to reach tourists and travellers. [Snippet, press account of the report; the search summary did not tie this text to one outlet, so confirm the exact source among [The News](https://thenews.com.pk/print/926870), [Friday Times](https://thefridaytimes.com/17-Jan-2022/administrative-negligence-led-to-murree-deaths-official-investigation) and [ARY](https://arynews.tv/inquiry-committee-district-admin-murree-tragedy/)]
- Road closure: roads were reportedly closed late — [Aaj](https://english.aaj.tv/news/30276261) [Full]. More than 30,000 vehicles had reportedly entered by 6 pm on 7 January with routes still open ([Tribune](https://tribune.com.pk/story/2338509/entertainment) [Snippet]); other outlets give about 21,000 vehicles, described inconsistently as stopped or taken out (ARY and Aaj per search summary, e.g. [ARY](https://arynews.tv/initial-probe-report-of-murree-tragedy-surfaces/) [Snippet; exact article not confirmed]). **These figures are unreconciled.**
- Snowfall: about four feet over 16 hours is reported in press accounts — [Aaj via search](https://english.aaj.tv/news/30275776/) [Snippet].
- Accountability: 15 officials removed — [Arab News](https://arabnews.pk/node/2009271) [Full]; the report ran to four volumes plus a shorter version — [Dawn](https://www.dawn.com/news/1670444) [Snippet].

**Swat, August 2022**
- About 1,000-1,200 tourists were stranded in Bahrain, Kalam and Madyan after floods damaged the roads to Mingora; the Honeymoon hotels were washed away. [Snippet] — [Arab News](https://arabnews.com/node/2150671/). No Swat-specific death toll or inquiry was found.

**Swat River, 27 June 2025**
- Toll varies by date: 12 bodies recovered of 17 trapped, four rescued ([Tribune, July](https://tribune.com.pk/story/2554020/1) [Snippet]); at least 14 dead, 10 from one family ([Dawn, 12 July](https://www.dawn.com/news/1923656) [Full]); 18 ([Tribune, August](https://tribune.com.pk/story/2560675/swat-drownings-highlight-rescue-failure) [Snippet; fetch blocked]). **The 18 figure needs a second source.**
- The 63-page Provincial Inspection Team report found: PDMA and district advisories were not effectively implemented; early warning systems malfunctioned; hotel owners did not warn tourists; Section 144 was laxly enforced; Rescue 1122 was delayed and under-equipped; **no risk classification existed for riverside tourist spots**; there were no district monsoon safety SOPs. — [Dawn](https://www.dawn.com/news/1923656) [Full]

**2025 monsoon**
- Buner, from 15 August: KP provincial deaths rose from about 307 to 411 by 31 August per PDMA ([ARY](https://arynews.tv/kp-floods-claimed-411-lives-confirms-pdma) [Snippet]); Buner 234 as of about 22 August ([ARY](https://arynews.tv/pakistan-floods-official-report-on-buner-disaster) [Snippet]). Tolls are preliminary and differ by date.
- Babusar, July 2025: cloudburst flash flood; roads blocked at 14-15 points; over 200 tourists rescued; deaths reported as 3 to 6 ([Dawn](https://www.dawn.com/news/1925829), [Aaj](https://english.aaj.tv/news/330425724)) [Snippet]. PMD issued GLOF alerts for GB and KP ([Dawn](https://www.dawn.com/news/1925829)) [Snippet].

**Closures are recurrent and reported**
- NHMP closed Murree Expressway to non-essential traffic in January 2026 from Phulgran Toll Plaza — [ProPakistani 1 Jan 2026](https://propakistani.pk/2026/01/01/murree-expressway-closed-for-traffic-after-heavy-snowfall/), [22 Jan 2026](https://propakistani.pk/2026/01/22/murree-expressway-closed-for-all-traffic-after-heavy-snowfall/) [Snippet].

### Inferences
Failure types differ, and this should shape the scope claim:

| Event | Failure type | What a planner would need |
|---|---|---|
| Murree 2022 | Forecast clear, road capacity and closure too late | Forecast gate, stranding check |
| Swat 2022 | Single access road cut | Return-reachability |
| Swat River 2025 | Riverbed exposure during a short rise; road status irrelevant | POI-level exposure by time |
| Buner 2025 | Extreme cloudburst, possibly very short lead | Probably not preventable at planning time; seasonal or district caution only |

Murree alone is an easy case: a simple threshold on the PMD advisory would likely block it. It is a good demonstration but weak evidence of model skill.

### Gaps
- The original Murree and Swat inquiry reports were not obtained; all findings are via press. Quote the primary documents in any thesis if they can be obtained.
- No inquiry specific to Buner, and no evidence about tourists among Buner casualties, was found.
- No final NDMA consolidated figure for the 2025 monsoon was retrieved.

## Is there NLP work on crisis or road-status extraction in Urdu or Roman Urdu? Any Pakistan-specific datasets? What is missing?

### Takeaway
Searches found no labelled Urdu or Roman Urdu crisis corpus and no road-status extraction work in either form. Neighbouring languages have been done, so the gap is real but is a "first for this language and task" gap.

### Cited Findings
- HumAID: 19 disasters, 2016-2019, includes the 2019 Pakistan earthquake, English only (non-English discarded for budget reasons). Roads fall inside a general infrastructure-damage class. [Full] — [HumAID](https://ar5iv.arxiv.org/html/2104.03090)
- CrisisNLP "Twitter as a Lifeline" includes a 2014 Pakistan Floods collection, about 1.24 million tweets, listed as English. [Snippet] — [arXiv 1605.05894](https://arxiv.org/pdf/1605.05894), [CrisisNLP](https://crisisnlp.qcri.org/lrec2016/lrec2016.html)
- CrisisBench has language tags, but whether any Urdu tweets are present was not confirmed. [Snippet] — [ar5iv](https://ar5iv.labs.arxiv.org/html/2004.06774)
- **Closest method template:** Bengali humanitarian classification on Cyclone Amphan tweets comparing mBERT, IndicBERT, MuRIL, XLM-R and GPT models, claiming a first for Bengali and reporting English CrisisBench is a poor training source for Bengali. [Snippet] — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S2212420925004972)
- Transliterated Hindi and Malayalam flood tweets (2021) were expert-labelled. This is the closest precedent for Roman-script code-mixing. [Snippet] — [arXiv 2108.13620](https://arxiv.org/pdf/2108.13620)
- **Closest Pakistan-specific NLP:** BERT on flood and heatwave complaints from the Pakistan Citizen Portal (2026), about 80% accuracy on floods, noting that translating Urdu and Roman Urdu to English loses nuance. It is complaints sentiment, not road status. [Snippet; publisher page blocked] — [Springer](https://link.springer.com/article/10.1007/s13753-026-00740-y)
- A study of NDMA's X communication during the 2022 floods, including Urdu messaging; whether it uses NLP is unknown. [Snippet] — [ResearchGate](https://www.researchgate.net/publication/398551218_NDMA_Crisis_Communication_on_Twitter_A_Case_Study_of_Floods_in_Pakistan_2022)
- A Kaggle "Floods in Pakistan 2022 tweets" dataset exists; its size, language and labels could not be read. [Title only] — [Kaggle](https://www.kaggle.com/datasets/revolutionarybukhari/floods-in-pakistan-2022-tweets-dataset)
- Roman Urdu transformer work exists for hate speech, not crisis — [PMC10143294](https://pmc.ncbi.nlm.nih.gov/articles/PMC10143294/) [Snippet].
- Road-status from social text exists in other languages: road hazards from tweets ([Fang et al.](https://www.cse.scu.edu/~yfang/p1223-fang.pdf) [Snippet]); East Java road condition monitoring ([2016](https://next.sciencegate.app/document/10.1109/elecsym.2016.7860992) [Snippet]); flood passability from images ([Lopez-Fuentes et al.](https://doaj.org/article/7e025e668a62474dae6d38d7fc0a1c4f) [Snippet]); Italian landslide tweets with BERT+CNN, 13,000+ posts ([Franceschini et al.](https://flore.unifi.it/handle/2158/1378732) [Snippet]). **Road-status-from-text is therefore not new as a task.**
- PDMA Madadgar app concept paper recommends Urdu support; it contains no NLP and no social data. [Full] — [Frontiers 2025](https://www.frontiersin.org/journals/communication/articles/10.3389/fcomm.2025.1593319/full)

### Inferences
- Missing, per these searches: an Urdu and Roman Urdu annotated corpus with road-specific slots (place, road, status open/partial/closed, cause, time), and evaluation of how well models trained elsewhere transfer to it.
- The official and news advisory stream may be more useful and easier to collect than public posts, since NHMP closure notices are widely repeated by the press.

### Gaps
- One search result described a ScienceDirect paper (S131915782300160X) as Urdu disaster-tweet classification, but its title concerns Urdu threatening content and the fetch was blocked. Treat it as **unverified and probably a mislabel**. Check it manually, since a true match would weaken the claim.
- ISCRAM proceedings were not directly searched; nothing from them surfaced. [Absence]
- Current X/Twitter or Facebook data access costs and terms were not researched. This is a major feasibility unknown.

## What public data exists for students, and could a historical replay evaluation be done? Has counterfactual replay been used for trip planners?

### Takeaway
A replay is feasible without live deployment. The key rule is to use only what was knowable at decision time. Replay exists for urban flood routing (Hanoi, 2026), but no tourist itinerary replay against real hazard events was found.

### Cited Findings
**Replay precedent**
- **Closest prior work:** Hanoi flood routing (Nov 2026) replays one storm with IMERG rainfall through a 3Di hydrodynamic model on an OSM network. Snapshot routing entered roads closed on arrival for 7.8% of 3,911 routes (95% CI 4.06-12.67%). Closures are simulated and unverified against measured water; one storm; point-to-point commuter trips; no POIs or itineraries. [Full] — [arXiv 2611.02479](https://arxiv.org/html/2611.02479)
- FunnelAudit replays logged recommender requests with controls reset; it is a different domain (responsibility auditing), useful only as vocabulary. [Snippet] — [arXiv 2609.06964](https://arxiv.org/pdf/2609.06964)
- No published backtest of a tourist itinerary recommender against historic storms or closures was found in two differently worded searches (counterfactual replay; backtesting). [Absence; thin, repeat in Scholar]

**Data**
- **Open-Meteo reanalysis:** ERA5 hourly 0.25 degrees from 1940, ERA5-Land 0.1 degrees from 1950, IFS 9 km from 2017, with snowfall and precipitation; snow depth in ERA5-Land only and flagged as tending to overestimate. Non-commercial, commercial and self-hosted licences exist; free quotas are on a separate page. [Full] — [Open-Meteo Historical](https://open-meteo.com/en/docs/historical-weather-api)
- **Open-Meteo forecasts as issued:** the Historical Forecast API starts around 2022 and stitches the first hours of each run, so it does not give what was forecast days earlier. The Previous Runs API gives fixed lead times of 1-7 days from January 2024, GFS from March 2021 and JMA from 2018. The Single Runs API has IFS HRES from March 2024. [Full] — [Open-Meteo Historical Forecast](https://open-meteo.com/en/docs/historical-forecast-api)
- **PMD station data is paid and restricted:** one published rate is PKR 18,000 per station, per year, per parameter for hourly surface data; monthly data can be PKR 200 per station-year-parameter. Requests need a research synopsis, data cannot be passed on or used in commercial value-added services, and supply is case by case. [Snippet] — [PMD Lahore charges](https://www.pmd.gov.pk/rmc/RMCK/images/dataCharges.pdf), [PMD terms](https://cdpc.pmd.gov.pk/cost.htm), [PMD Punjab](https://rmcpunjab.pmd.gov.pk/Services-Climate-Requests.php), [NAMC](https://namc.pmd.gov.pk/data-cost.php)
- **Landslide catalogue:** 762 landslides within 10 km of the Karakoram Highway, with precipitation, NDVI and road distance. This is a susceptibility layer only, and the region is outside Swat and Murree. [Snippet] — [ScienceDB](https://www.sciengine.com/CSD/doi/10.11922/11-6035.csd.2022.0007.zh)
- **Road closures:** no official NHMP archive was found. Press reports of closures do exist ([ARY](https://arynews.tv/murree-expressway-closed-for-traffic-amid-heavy-snowfall), [Geo](https://www.geo.tv/latest/392150-murree-closed-for-all-types-traffic-due-to-heavy-snow-rush-of-tourists)) [Snippet].

### Inferences
- **Leakage is the central design risk.** ERA5 is hindsight and must not drive a decision made on 6 January 2022.
- For Murree 2022, as-known inputs would be the press-documented PMD advisory, and possibly GFS through Previous Runs (documented as starting March 2021). The team must first confirm that GFS snowfall is actually returned for Murree on that date.
- For events from 2024 onward, more models are available as issued.
- Suggested replay event set: Murree Jan 2022, Swat Aug 2022, Swat River June 2025, Babusar July 2025, Buner Aug 2025, Murree Jan 2026, **plus calm days and moderate alert days**. Without calm days, a planner that refuses everything scores perfectly.
- Report safety and cost together: unsafe-trip rate and the rate of good trips wrongly blocked.

### Gaps
- Availability of archived PDMA, NDMA and NHMP advisories was not established; the searches returned nothing on those archives.
- IMERG access and OSM coverage of Swat and Galiyat roads were not checked in this run. OSM quality on minor valley roads should be audited by the team.
- Open-Meteo free-tier limits were not read.

## What model could students train, and how would it be evaluated?

### Takeaway
Two small self-trained models are realistic: a fine-tuned Urdu and Roman Urdu road-status classifier, and a gradient-boosted closure-risk model. The limiting factor is positive labels and annotation time, not compute.

### Cited Findings
- Comparable text setups use mBERT, IndicBERT, MuRIL and XLM-R on crisis tweets — [Bengali study](https://www.sciencedirect.com/science/article/abs/pii/S2212420925004972) [Snippet].
- BERT+CNN on 13,000+ manually labelled landslide posts is a useful upper reference for annotation scale — [Franceschini et al.](https://flore.unifi.it/handle/2158/1378732) [Snippet].
- Tree models work well on tabular hazard data: LightGBM on avalanche susceptibility ([Applied Sciences](https://www.mdpi.com/2076-3417/15/21/11631) [Snippet]); RF and XGBoost on KKH landslides ([Land 2025](https://doi.org/10.3390/land14010172) [Snippet]).

### Inferences (proposed design, not sourced results)
**Text model**
- Fine-tune MuRIL or XLM-R on 2,000-4,000 labelled posts and headlines. Labels: relevance, status (open, partial, closed), cause.
- Resolve place names against a hand-built gazetteer. This fits the project rule that LLMs never produce coordinates.
- Evaluate with macro-F1 per script, held out by event, against keyword and TF-IDF baselines, and report inter-annotator kappa.

**Closure-risk model**
- LightGBM per road segment per day, using forecast-as-issued weather, terrain, season, weekend or holiday, and recent text signals.
- Split by season or event, never randomly. Report PR-AUC, Brier score and calibration, and lead-time curves at 24, 48 and 72 hours.
- Compare against a rule baseline such as "PMD alert active" and a snowfall threshold. If the model cannot beat the rule, say so.

**Bias:** closure labels from news only record closures that got reported. Calm days are assumed negatives, and this must be stated as a limitation.

**Calendar:** from today (November 2026) to June 2027 is about seven months. The winter 2026-27 snow season can be collected live, but the monsoon cannot be, so monsoon work must rely on past events.

### Gaps
- The number of distinct closure events recoverable per road is unknown. A two-week labelling pilot should establish this before committing.

## Exactly what is already published, so that the gap claim is safe?

### Takeaway
Safe claim: "To our knowledge, no published work evaluates tourist itinerary planning against replayed real hazard and closure events in mountain regions, or provides a road-status corpus in Urdu and Roman Urdu." Unsafe claims: first hazard-aware orienteering, first disaster replay routing, first road-closure detection from text, or first risk-aware itinerary.

### Cited Findings
Closest matches, from about 14 differently worded gap-related queries (robust/stochastic orienteering; risk-aware itinerary; hazard-aware or chance-constrained closure orienteering; evacuation-aware; LLM safety benchmarks; replay and backtesting; Roman Urdu and multilingual crisis; mountain route risk):

| Prior work | What it does | What it leaves open | Evidence |
|---|---|---|---|
| [Hazardous OP](https://onlinelibrary.wiley.com/doi/full/10.1002/net.22129), [Hazardous Team OP](https://link.springer.com/article/10.1007/s10288-026-00625-2) | Node failure risk in orienteering | No edges, closures, tourists or real hazards reported | Snippet |
| [Lau et al.](https://arxiv.org/pdf/1210.4874) | Risk-sensitive time-dependent tourist-style orienteering | Delay only | Snippet |
| [OP survey](https://arxiv.org/pdf/2512.16865) | Mentions road condition uncertainty | **Unresolved; highest priority to check** | Snippet |
| [UTP-Bench](https://arxiv.org/html/2609.02421v1) | Uncertainty-aware LLM itineraries in India | No hazards or replay | Full |
| [Hanoi routing](https://arxiv.org/html/2611.02479) | Replay with closures | Urban, simulated closures, no itinerary | Full |
| [RiskCheck](https://utahavalanchecenter.org/blog/88229) | Route avalanche risk score | Scores a route only | Snippet |
| [Bengali crisis NLP](https://www.sciencedirect.com/science/article/abs/pii/S2212420925004972) | Template for a low-resource crisis corpus | Not Urdu; not roads | Snippet |
| [Citizen Portal BERT](https://link.springer.com/article/10.1007/s13753-026-00740-y) | Pakistan flood complaints | Not road status | Snippet |
| [Road closure GitHub project](https://github.com/vgiannotta/Optimizing-Evac-Routes) | Closure labels from tweets | Not peer-reviewed; English presumably | Snippet |

### Inferences: candidate ideas (ranked)

#### 1. Hazard replay benchmark for tourist itinerary planners (recommended core)
- **Idea:** Rerun the planner on past dangerous and normal days using only information available then, and count how often it sends tourists into danger and how many good trips it wrongly cancels.
- **Why interesting:** Directly answers "would it have sent people into Murree?", and gives a reusable test.
- **Evidence unstudied:** [Hanoi](https://arxiv.org/html/2611.02479) and [UTP-Bench](https://arxiv.org/html/2609.02421v1) read in full, neither does this. Beyond those, **absence only**.
- **Feasibility:** High. Offline, cheap; event log built by hand.
- **Model:** Closure-risk model (idea 3) as the tested component.
- **Evaluation:** Unsafe-exposure rate, false-block rate, utility lost, compared with no-hazard TOPTW, PMD-rule gate, and learned model.
- **Risk:** Few events; Murree is too easy; hindsight leakage; forecast archives thin before 2024.

#### 2. Urdu and Roman Urdu road-status corpus and classifier
- **Idea:** Teach a model to read posts and advisories and say which road is open or closed, and why.
- **Why interesting:** A shareable dataset for an underserved language, and the clearest "self-trained model" for the university.
- **Evidence unstudied:** HumAID English-only (Full); Bengali and Hindi precedents (Snippet); no Urdu or Roman Urdu crisis corpus found (**absence only**, one suspicious paper unverified).
- **Feasibility:** Medium. Annotation is achievable with Urdu-speaking team members; collection access is unknown.
- **Model:** Fine-tuned MuRIL or XLM-R.
- **Evaluation:** Macro-F1 by script and event hold-out, kappa, transfer test from CrisisBench.
- **Risk:** Platform terms and API costs; redistribution limits on the data; noisy place names.

#### 3. Forecast-as-issued closure risk for tourist roads
- **Idea:** Estimate the chance a named road closes in the next 1-3 days.
- **Why interesting:** Moves from static susceptibility maps to day-level usable risk.
- **Evidence unstudied:** KKH and mountain highway work found is susceptibility (Snippet); no day-level closure predictor for these roads found (**absence only**).
- **Feasibility:** Medium, limited by labels.
- **Model:** LightGBM, optionally with text features from idea 2.
- **Evaluation:** Season hold-out, PR-AUC, Brier, lead-time curves, rule baseline.
- **Risk:** Few closures per road; reporting bias; coarse weather grids over steep terrain.

#### 4. Return-reachable orienteering with edge closure risk
- **Idea:** Build itineraries that keep a way out if a road closes, rather than only maximising places visited.
- **Why interesting:** A real algorithmic contribution beyond node-hazard models and a natural extension of the existing TOPTW.
- **Evidence unstudied:** [HOP](https://onlinelibrary.wiley.com/doi/full/10.1002/net.22129) is node-based (Snippet); **the survey's road-condition work is unresolved, so this is the most exposed claim.**
- **Feasibility:** Medium-high, as a scenario-sampling extension of the existing solver.
- **Model:** None by itself; consumes idea 3's probabilities.
- **Evaluation:** Stranding probability vs score trade-off under replay; runtime.
- **Risk:** An OR reviewer may see it as incremental.

#### 5. Riverside dwell-time exposure for POIs
- **Idea:** Avoid scheduling river-edge stops during risky windows.
- **Why interesting:** Directly matches the Swat inquiry's finding of no [risk classification for riverside spots](https://www.dawn.com/news/1923656), and catches a failure road models miss.
- **Evidence unstudied:** **Absence only.**
- **Feasibility:** Low-medium; gauge and discharge data availability not established.
- **Model:** Rule-plus-classifier on terrain and upstream rain.
- **Evaluation:** Replay on June 2025 and other riverside incidents; very few events.
- **Risk:** Hard to validate. A wrong "safe" signal is the worst product outcome; show as caution only.

**Recommended package:** 1 + 2 + 3 as the thesis, with 4 as the optimiser contribution if time permits. Publishable venue level is my judgement only: a regional conference, ISCRAM-style or a workshop paper looks realistic; a top OR journal does not on this timeline. Product wording should never tell a user a route is safe; it should present advisory, risk and source with timestamps.

### Gaps
- Before freezing the claim, the team should: read arXiv 2512.16865 in full; verify S131915782300160X; run Scholar and Scopus searches on the same query families; and re-check arXiv close to submission, since directly relevant papers (UTP-Bench, Hanoi) appeared within the last three months.
