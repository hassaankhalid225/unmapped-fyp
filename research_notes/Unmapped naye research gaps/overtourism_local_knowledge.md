# Harm of revealing hidden places and the role of community knowledge: research gap check for Unmapped

Evidence tags used throughout:
- **[FT]** = page was opened and read through a fetch (via a summarising fetch tool, so still check exact wording before quoting).
- **[S]** = seen only as a search-result snippet or summary. Treat as a lead; the team must open the paper before citing it.
- **[AoE]** = absence of evidence only. "I did not find it" after a limited search (web search only; no direct ACM DL, Scopus, or Google Scholar access). It does not show that the work does not exist.

Two important papers could not be opened (HTTP 403): the Swat ecological-stressors paper and the Current Issues in Tourism "digital overtourism" paper. Both are [S] only.

## 1. What 2024-2026 work addresses overtourism-aware or sustainability-aware recommendation, geotag-driven damage, fairness to local providers, or capacity constraints in trip planning?

### Takeaway
This space is active, so "sustainable tourism recommender" alone is not a gap. Published work is mainly about European cities, operates at city or destination level, uses popularity, CO2 and seasonality as proxies, and assumes every candidate may be shown. The published literature itself names the "hidden gems become new hotspots" problem as open.

### Cited Findings
**Sustainability-aware recommendation**
- Modeling Sustainable City Trips integrates CO2e emissions, destination popularity and seasonality into travel recommendation [S] — [arXiv 2403.18604](https://arxiv.org/pdf/2403.18604)
- A RAG approach adds a sustainability metric based on city popularity and seasonal demand at the prompt augmentation step [S] — [arXiv 2409.18003](https://arxiv.org/html/2409.18003)
- SmartSustain (Oct 2025, RS4SD workshop at CIKM 2025) is a city-trip web app combining CO2e, popularity, seasonality and interest matching [S] — [arXiv 2510.17355](https://arxiv.org/abs/2510.17355)
- Collab-Rec uses multiple LLM agents for personalization, popularity and sustainability, motivated by models returning canonical hubs even when users ask for "hidden gems" [S, not opened] — [arXiv 2508.15030](https://arxiv.org/html/2508.15030)
- TRACE (2026) is a multi-agent conversational recommender for sustainable European city trips, evaluated with 24 participants and 107 valid conversations. About 60% reported reconsidering their initial choice. It states that nudging users to less popular places "may inadvertently create new hotspots, shifting rather than reducing overtourism" and lists destination capacity only as a future signal. Capacity limits, disclosure control and local community input are not addressed [FT] — [arXiv 2604.14223](https://arxiv.org/html/2604.14223)

**LLM concentration audits**
- Current Issues in Tourism (2026): 420 recommendations from ten AI systems over 14 queries; apparent diversity conceals structural concentration; defines "digital overtourism" as upstream concentration of visibility [S, full text 403] — [Tandfonline](https://www.tandfonline.com/doi/full/10.1080/13683500.2026.2654066)
- Destination (Un)Known (AI, 2025): persona-based audit; models favour mainstream destinations [S] — [DOI 10.3390/ai6090236](https://doi.org/10.3390/ai6090236)
- A GPT study on Czech destinations reports strong bias toward established hotspots [S; venue and methods not visible] — [ResearchGate](https://www.researchgate.net/publication/391286673_THE_ALGORITHM_EFFECT_HOW_AI-DRIVEN_TRAVEL_PLANNING_FUELS_OVERTOURISM)

**Fairness and local stakeholders**
- Multistakeholder Fairness in Tourism (semi-systematic review; Scopus 180 filtered to 44 papers): treats popularity-bias mitigation as a proxy for overtourism; reports that computer science rarely engages stakeholder needs directly and has little procedural fairness; recommends participatory workshops and community planning to co-create fairness definitions [FT] — [arXiv 2508.20496](https://arxiv.org/html/2508.20496)
- Same paper relays Banerjee et al. (2023) identifying a gap in fairness research on society and sustainability [FT, secondary] — [arXiv 2508.20496](https://arxiv.org/html/2508.20496)
- Earlier review treats local businesses and destination organisations as stakeholders, and notes tourism fairness work centres on accommodation and restaurants [S] — [PMC10206003](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10206003/)
- Fair Agents (2026 preprint) lists local businesses and communities wanting to avoid overtourism as stakeholders [S] — [arXiv 2605.02379](https://arxiv.org/pdf/2605.02379)

**Capacity and crowding in itinerary planning**
- SCAIR line: crowd-aware itinerary recommendation as social-welfare optimisation, tested on theme-park data; 2025 Journal of Big Data version [S] — [arXiv 1909.07775](https://arxiv.org/pdf/1909.07775), [DOAJ](https://doaj.org/article/4487f4d9a7cb442aa918acfe2f585dc7)
- A CETRA 2026 paper on a Kanazawa planner uses predicted crowding and says few systems integrate crowding into end-to-end itinerary generation [S] — [CETRA](https://cetra.grad.hr/archive/cetra2026papers/2041.pdf)
- Centralised group-trip planning with activity reservations in congested areas (Computers and Operations Research, 2024; attribution to Slootweg et al. from the search summary) reportedly beat first-come-first-served on happiness and fairness [S] — [CWI](https://ir.cwi.nl/pub/34122)

**Simulation**
- An agent-based model of urban overtourism tests management strategies but has no recommender [S] — [DOI 10.3390/su17073248](https://doi.org/10.3390/su17073248)
- Agent-based modelling has been used to show recommenders reinforcing popularity over time, outside tourism [S] — [arXiv 2108.11068](https://arxiv.org/pdf/2108.11068)
- Counterpoint: a platform for marginal territories claims it overcomes the "hidden gem" problem, framed around lack of visibility rather than harm [S] — [Springer](https://link.springer.com/article/10.1007/s40558-025-00327-1)

### Inferences
- The field's unit of analysis is mostly the city, and its assumption is that exposure is good once redistributed. Unmapped's unit is the fragile, low-data rural POI where exposure itself may be the harm. This is the defensible difference.
- Capacity work (SCAIR, reservations) assumes managed venues with known capacity and a central planner. Pakistani mountain POIs have neither, so capacity must be estimated with uncertainty.
- TRACE's "sustainability paradox" statement is useful: a 2026 paper names the exact problem and defers it.

### Gaps
- No direct ACM DL search for RecSys, UMAP, FAccT, CHI, COMPASS, or ICTD proceedings was possible. Venue coverage is incomplete.
- A second paper also named TRACE ([arXiv 2605.07677](https://arxiv.org/pdf/2605.07677)) and the POI pitfalls paper ([arXiv 2507.13725](https://arxiv.org/pdf/2507.13725)) surfaced but were not opened.

## 2. Is there evidence of social media causing damage to hidden places, including in Pakistan's north?

### Takeaway
Evidence of tourism harm in northern Pakistan is real, but evidence that social media or geotags specifically caused it is weak. In the Pakistani sources found, roads and surging domestic tourism are the named drivers. Unmapped should claim "exposure and access pressure", not "geotags destroy places".

### Cited Findings
**Causal evidence on geotagging (mixed)**
- A 2022 Central Washington University thesis on Alpine Lakes Wilderness combined geotag mapping with visitor surveys: social media influences some decisions, but few visitors consider geotags specifically [S] — [CWU](https://digitalcommons.cwu.edu/etd/1774/)
- Yellowstone officials are reported as aware of geotag-driven crowds at previously quiet places (journalism, not measurement) [S] — [Mountain Journal](https://mountainjournal.org/geotagging-bringing-hordes-to-wild-places-and-there-is-a-cost/)
- Most other "geotagging ruins nature" material found is opinion or advocacy [S] — e.g. [Natural Habitat](https://www.nathab.com/blog/social-media-summer-travel-tip)

**Northern Pakistan: ecology and waste**
- Swat integrated assessment: nitrate 33% higher in high-tourism areas, associated with hotel sewage; recommends geofenced visitor quotas, circular waste systems and community-led ecotourism certification [S only; full text 403; confirm numbers] — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0959652625015483)
- A Pakistan stakeholder study covering Murree, Swat, Chitral, Naran and Kaghan names Naran as over-consumed through over-tourism [S] — [PMC9389488](https://pmc.ncbi.nlm.nih.gov/articles/PMC9389488/)
- Kumrat: a travel-site piece reports loss of green cover and plastic-filled riverbanks after the road to Thal was improved in 2018 (attributed to locals and a photographer; low rigour, date unconfirmed) [S] — [Destinations.com.pk](https://destinations.com.pk/will-the-pristine-kumrat-valley-become-another-murree/)
- KP reportedly set a Rs 20,000 littering fine for Kalam and Kumrat (date unconfirmed; URL gives no headline) [S] — [ProPakistani](https://propakistani.pk/?p=363243)
- Gilgit-Baltistan: domestic tourists nearly outnumbered the 1.5 million residents over two summers, up from just over 50,000 a decade earlier (commissioner's statement); only one town has sewerage; garbage dumped or burned near a glacial lake [FT, 2020 report] — [Michigan Public](https://www.michiganpublic.org/2020-02-15/why-pakistanis-in-the-otherworldly-highlands-arent-happy-to-see-pakistani-tourists)

**Murree: capacity failure with deaths**
- In January 2022 at least 22 tourists died stranded in snow; a five-member inquiry was formed [S] — [Al Jazeera](https://www.aljazeera.com/news/2022/1/10/pakistan-sets-up-committee-to-investigate-murree-deaths)
- Capacity figures conflict: over 13,000 vehicles against a capacity of 4,000 [S] — [Dawn](https://www.dawn.com/news/1668586); around 5,000 parking, and a preliminary report figure of 32,000 [S, as summarised across [Tribune](https://tribune.com.pk/story/2338509/entertainment) and [ARY](https://arynews.tv/initial-probe-report-of-murree-tragedy-surfaces/); which outlet gave which number was not confirmed]
- Entry was reportedly not stopped after capacity was reached, and a ban was lifted after traders protested [S] — [Daily Pakistan](https://en.dailypakistan.com.pk/16-Jan-2022/travel-to-murree-allowed-after-local-traders-hold-strike-against-ban)

**Women, families and cultural sensitivity**
- Gilgit-Baltistan residents reported visiting men photographing local women without consent and posting images with dishonouring comments; signs now ban photography in some areas [FT] — [Michigan Public](https://www.michiganpublic.org/2020-02-15/why-pakistanis-in-the-otherworldly-highlands-arent-happy-to-see-pakistani-tourists)
- Two men arrested at Kalam over harassing a tourist family in Usho Valley, 2022 [S] — [Friday Times](https://thefridaytimes.com/25-Jun-2022/police-arrest-two-men-in-swat-for-harassing-tourist-couple)
- Press commentary cites 2018 harassment cases in Kalash [S] — [Dawn](https://dawn.com/news/amp/1696531)

### Inferences
- Murree shows capacity is a safety issue as well as an environmental one, and that trader livelihoods push against restriction. This makes the discovery-harm tradeoff a real multi-stakeholder conflict.
- Conflicting Murree capacity numbers suggest any simulator must treat capacity as an uncertain range.
- The women's privacy harm is the most distinctive South Asian angle. It is about a place's social use (women's water points, family fields), which popularity and CO2 proxies cannot detect.

### Gaps
- No dedicated carrying-capacity or waste-per-visitor study for Kumrat, Naran or Swat was found [AoE]. KP Tourism, KITE project documents and Pakistani journals need a manual check.
- No study tying a specific viral post to measured damage in Pakistan was found [AoE].
- No peer-reviewed survey of how women in Swat or Galiyat perceive tourism was found [AoE]. The strongest source is about Gilgit-Baltistan, not the target regions.
- No Galiyat Development Authority entry-limit study was found [AoE].

## 3. Has anyone built a "should this place be revealed?" classifier or disclosure-control policy for POIs? Can biodiversity location obfuscation transfer?

### Takeaway
No POI-level reveal-or-withhold classifier, or tiered disclosure policy for tourism recommenders, was found across differently worded queries [AoE]. Disclosure control does exist in biodiversity, archaeology, sacred sites and humanitarian mapping, but as manually listed rules. POI privacy research protects the user's location, a different problem.

### Cited Findings
**Different problem: user-location privacy**
- POI privacy work obfuscates users' check-ins, e.g. generalising to category or setting thresholds by visit-derived sensitivity [S] — [MDPI](https://www.mdpi.com/2079-9292/11/7/1153), [Elsevier](https://www.sciencedirect.com/science/article/abs/pii/S0020025520307039)
- Noise-based protection has limits: an attacker reportedly re-identified at least 63% of POIs despite strong obfuscation [S] — [arXiv 1410.7744](https://arxiv.org/pdf/1410.7744) (older; attribution among the returned papers should be checked)

**Biodiversity (closest transfer)**
- iNaturalist replaces public coordinates with a random point in a 0.2 x 0.2 degree box, and auto-obscures taxa threatened by disclosure [S] — [iNaturalist help](https://help.inaturalist.org/en/support/solutions/articles/151000233080-how-does-inaturalist-protect-the-locations-of-sensitive-species-)
- Camera-trap study: random 1 km obfuscation may be weaker than assumed, since images can narrow locations (an estimated 87% candidate-area hit) [S] — [arXiv 2106.11236](https://arxiv.org/pdf/2106.11236)
- Conservation Biology study (2025, per snippet): obscuring distorted species distribution models for three Korean species; only 4 of 170 articles acknowledged obscured data [S] — [Ewha](https://pure.ewha.ac.kr/en/publications/impact-of-obscured-data-on-species-distribution-models/)
- Forum commentary says records imported unobscured can expose true locations in GBIF, and few cases of harm from iNaturalist records are known (anecdotal) [S] — [iNaturalist forum](https://forum.inaturalist.org/t/should-more-observations-be-obscured-automatically/53357)

**Heritage, sacred sites, humanitarian**
- Ontario restricts its archaeological dataset citing looting risk [S] — [Ontario](https://data2.ontario.ca/dataset/ontario-archaeological-sites)
- Washington exempts archaeological location records from disclosure [S] — [RCW 42.56.300](https://www.codepublishing.com/WA/RCW/42.56.300)
- Michigan guidance advises low-resolution maps and not publishing coordinates, and appears to warn against entering site-file data into general-purpose AI platforms (truncated in the snippet) [S] — [Michigan SHPO](https://www.miplace.org/4a03d5/globalassets/documents/shpo/programs-and-services/archaeology/crm-106-and-research/archaeo-standards-fact-sheets/archaeology-standards-guide-6.pdf)
- US federal guide advises against disclosing significance or precise location of sacred sites to outsiders [S] — [BIA](https://www.bia.gov/sites/default/files/media_document/sacred_sites_guide_508_2023-1205.pdf)
- A vendor guide describes geofenced content locks and a site vulnerability matrix for map-based tourism apps (commercial, but the nearest product pattern) [S] — [Driftscape](https://www.driftscape.com/post/indigenous-storytelling-map-tourism-apps)
- Humanitarian practice treats location data as dual-use, with restricted access [S; secondary source] — [Coaching Toolbox](https://app.coachingtoolbox.net/pages/c-share-the-map-only-with-humanitarian-organizations-under-strict-agreements-601587); a 2024 Sudan OSM study argues for do-no-harm, conflict-sensitive strategies [S] — [Frontiers](https://www.frontiersin.org/articles/10.3389/fclim.2024.1439940/full)

### Inferences
- A transferable idea set: sensitivity lists become learned sensitivity scores, coarsening boxes become tiered disclosure, and restricted-access agreements become guide-only release.
- Coarsening a place is weaker than coarsening a species record. A photo, a named landmark, or an LLM-written description can reveal it. The product must control text and images, not just coordinates.
- A model must not override community decisions. The sacred-site and data-sovereignty sources point to default-exclude and consent. So the model should triage for human decision and predict what a guide would flag, not grant permission.

### Gaps
- No evaluation was found of whether hiding a place's coordinates actually protects it [AoE]. This limits any claim of real-world protection.
- Nothing was found on rock-climbing crag access disclosure (the query returned nothing relevant). Worth a separate check.
- No Swat-specific security or advisory source was found; the conflict-sensitive tier needs a Pakistani or official advisory source.

## 4. What is known on crowdsourcing from local guides or low-literacy communities, voice-based collection, participatory mapping in Pakistan or South Asia, human-in-the-loop verification, and active learning to minimize field verification?

### Takeaway
Pakistan has strong voice-interface precedent and new open speech corpora, but no work was found that collects tourism POI knowledge from guides by voice [AoE]. Active learning for reducing POI field visits is also not found [AoE], and adjacent work warns active learning may not beat random selection.

### Cited Findings
- Karamad: IVR crowdsourcing for low-literate workers in Pakistan; 6-month deployment, 725 workers, 3,939 tasks without advertising or subsidies [S; venue and year unverified] — [ResearchGate](https://www.researchgate.net/publication/351419304_Karamad_A_Voice-based_Crowdsourcing_Platform_for_Underserved_Populations)
- Polly spread to over 165,000 users via 636,000 calls in a year; Baang reached 10,000 users and 44,000+ voice messages in eight months; 42% of Pakistani adults reportedly face literacy barriers to text interfaces [S] — [CACM](https://cacm.acm.org/research/the-internet-of-the-orals)
- Crowdsourced Marathi speech from low-income workers was comparable in quality to university students' [S] — [Microsoft Research](https://microsoft.com/en-us/research/?p=731392)
- Common Voice Pakistan (LREC 2026): open corpus effort for 39 indigenous languages [S] — [ACL Anthology](https://aclanthology.org/2026.lrec-1.265/)
- Pashto Common Voice: open corpus for a language with about 60 million speakers [S] — [arXiv 2603.27021](https://arxiv.org/pdf/2603.27021), [analysis](https://arxiv.org/html/2602.14062v1)
- A participatory project mapped "at risk" intangible heritage landscapes in northern Pakistan after disaster [S; full text unavailable] — [Springer DOI](https://doi.org/10.1007/978-981-13-6237-8_8)
- Scholars caution that participatory mapping is embedded in local politics and territorial conflict [S] — [ANGOC](https://angoc.org/wp-content/uploads/2018/04/Chapter-2-Participatory-Mapping.pdf)
- Local guides are recommended in Swat, and advice is to inform village leaders (older trekking guide; practical only) [S] — [American Alpine Club](https://publications.americanalpineclub.org/articles/12199430100/Pakistan-Trekking-Guide)
- Change-detection overview: active learning is cost-effective but understudied for map updating [S] — [arXiv 2503.14109](https://arxiv.org/pdf/2503.14109)
- AAAI 2020 land-cover study: random labelling points outperformed or nearly matched standard active learning queries [S] — [AAAI](https://ojs.aaai.org/index.php/AAAI/article/view/5633)
- Mapillary's human verifier needed two matching confirmations and was deprecated because it could not keep up [S] — [Mapillary](https://blog.mapillary.com/product/2017/10/18/mapillary-verifier-tool.html)

### Inferences
- Any active-learning claim must include a random baseline, since random can win. A negative result is still reportable.
- Guide data has politics: guides have a business interest in promoting or hiding places, and one guide does not speak for a village. Label disagreement is itself data worth modelling.
- Guides are not the same as residents. Women's privacy labels from male guides alone would be biased, which is a real validity threat.

### Gaps
- No Urdu or Pashto speech-to-structured-POI extraction was found [AoE].
- No published data on Pakistani guide smartphone use or literacy was found.
- Whether ASR is adequate for Swati Pashto, Kohistani or Hindko field recordings is unknown; Common Voice coverage per dialect was not checked.
- Recent CHI, COMPASS and ICTD papers were not found by this search, likely a tool limitation.

## 5. What model could students train and how would it be evaluated? (candidate ideas)

### Takeaway
The best candidate is a guide-labelled, tiered disclosure model (Idea A), evaluated with a visitor-pressure simulation (Idea B), with voice collection (Idea C) as the data engine. Publishable as a dataset plus method plus simulation at a venue such as COMPASS, ICTD, or a RecSys sustainability workshop, not as a top-tier ML result. Idea E is the weakest.

### Cited Findings
The design below is my proposal; its evidence base is the sources in sections 1-4. Sample sizes and metrics are planning judgments, not sourced benchmarks.

#### Idea A: Reveal-or-Protect, a tiered disclosure model (recommended core)
- **Plain idea:** For each hidden place, predict how much to reveal: exact pin, approximate area, "go with a local guide", or do not show. Guides provide labels and reasons (ecology, women and family privacy, sacred or cultural, safety or conflict, access and capacity).
- **Why interesting:** It moves the question from "which place to recommend" to "should this place be shown, and how precisely".
- **Evidence unstudied:** TRACE does not address disclosure control or community input ([FT](https://arxiv.org/html/2604.14223)); the fairness review says computer science has little procedural fairness ([FT](https://arxiv.org/html/2508.20496)). Disclosure practice elsewhere is manual ([iNaturalist](https://help.inaturalist.org/en/support/solutions/articles/151000233080-how-does-inaturalist-protect-the-locations-of-sensitive-species-)). **That no such classifier exists rests on absence of evidence only.**
- **Feasibility:** High. Tabular and small-text; laptop compute. Planning target of roughly 200-400 POIs, each rated by 3 or more raters. Needs guide access in 2 regions and an ethics approval.
- **Model to train:** Ordinal gradient-boosted model (LightGBM or CatBoost) on features: distance from road, slope and elevation, forest or water proximity from open geodata, nearby settlement density, OSM tags, online mention counts, category, plus embeddings from a small fine-tuned multilingual sentence model on guide notes. Multi-output head for harm reason. Include abstain-and-escalate through calibrated uncertainty. Self-built and not an API wrapper.
- **Evaluation:** Leave-one-valley-out cross-validation (random splits would leak geography). Quadratic weighted kappa against guide consensus; report inter-rater agreement as the ceiling. Main safety metric is the under-protection rate: truly restricted places given an exact pin. Baselines: popularity threshold, simple rule list, zero-shot LLM.
- **Risk:** Small, subjective labels; low agreement; the label set may reflect guide interests. Sensitive coordinates in the dataset require restricted storage, and the public release must be coarsened. Model should recommend, with a human or community veto.

#### Idea B: Hidden-gem burnout simulator (recommended evaluation and second contribution)
- **Plain idea:** Simulate many seasons of tourists using the planner, and test which disclosure policy keeps places from being overloaded while tourists remain satisfied.
- **Why interesting:** It directly tests the paradox TRACE raises.
- **Evidence unstudied:** No agent-based model of a hidden-gem recommender over repeated cycles found; urban ABM lacks a recommender ([S](https://doi.org/10.3390/su17073248)), and crowd-aware itineraries target managed venues ([S](https://arxiv.org/pdf/1909.07775)). **Absence of evidence only.**
- **Feasibility:** High. Pure Python; connects to the Unmapped planner.
- **Model:** Agent-based simulator with a visibility feedback loop (visits increase future mentions). Compare policies: full reveal, popularity penalty, hard capacity cap, staged release with quota, and the Idea A tiers. Optional: a small contextual bandit or RL policy, only if time allows.
- **Evaluation:** Overload-days per POI, visit concentration (Gini), time to tipping point, user utility lost, guide income distribution. Sensitivity analysis over capacity and tourist compliance, since Murree capacity sources themselves disagree (4,000 vs 32,000) ([S](https://www.dawn.com/news/1668586)).
- **Risk:** Results depend on assumptions and show relative policy behaviour only, not real-world harm. Reviewers may call it synthetic. Calibrate where possible using official counts.

#### Idea C: Guide voice-to-POI pipeline with verification budget
- **Plain idea:** Guides leave voice notes in Urdu or Pashto; the system turns them into structured place records and picks which uncertain records deserve a physical check.
- **Why interesting:** Combines Pakistan's strong voice precedent with an unaddressed tourism use.
- **Evidence unstudied:** Voice precedent exists for jobs and speech data ([Karamad, S](https://www.researchgate.net/publication/351419304_Karamad_A_Voice-based_Crowdsourcing_Platform_for_Underserved_Populations)), corpora are new ([S](https://aclanthology.org/2026.lrec-1.265/)), and map-update active learning is understudied ([S](https://arxiv.org/pdf/2503.14109)). **Tourism-specific absence is absence of evidence only.**
- **Feasibility:** Medium. Fine-tuning Whisper on a small Urdu or Pashto set is doable on free GPUs, but dialect accuracy is uncertain and needs a pilot.
- **Model:** Fine-tuned Whisper-small; small NER or slot-extraction model on transcripts; a verifier ranking records by expected value of a field trip (uncertainty, travel cost, harm tier).
- **Evaluation:** WER by dialect; slot F1; field trips needed to reach a target accuracy against a random strategy and a nearest-first strategy, replayed on already-verified records.
- **Risk:** Random may tie with active learning ([S](https://ojs.aaai.org/index.php/AAAI/article/view/5633)); field cost; ASR weak on minority dialects; consent for voice data. Guide IVR at scale is out of scope; a WhatsApp voice-note workflow is more realistic.

#### Idea D: Harm-aware text reveal check (small add-on)
- **Plain idea:** Test whether a generated description leaks a protected place even when the pin is coarse.
- **Why interesting:** Image-based re-location weakens obfuscation in the camera-trap case ([S](https://arxiv.org/pdf/2106.11236)).
- **Evidence unstudied:** No tourism equivalent found. **Absence of evidence only.**
- **Feasibility:** High, if bounded to text.
- **Model:** Small classifier or retrieval attack: can the place be re-identified from the output among candidates?
- **Evaluation:** Re-identification rate at each tier before and after a filter.
- **Risk:** Narrow; best as one section of a paper.

#### Idea E: Fair exposure for local guides and homestays (not recommended as the main gap)
- **Plain idea:** Re-rank so small local providers get fair visibility.
- **Why interesting:** Directly benefits livelihoods.
- **Evidence unstudied:** Weak. Provider fairness in tourism has been reviewed and worked on ([PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10206003/), [FT](https://arxiv.org/html/2508.20496)). Novelty would rely only on the Pakistani context.
- **Feasibility:** Medium; needs provider and booking data the team lacks.
- **Model:** Re-ranking with exposure constraints.
- **Evaluation:** Exposure Gini, simulated income.
- **Risk:** Likely judged incremental. Use as a metric in Idea B.

### Inferences
- A combined A + B project with C in reduced form fits the June 2027 timeline. Suggested order: ethics approval and label protocol first (late 2026), collection through spring 2027 (winter limits field access to high valleys), simulation in parallel.
- Likely contribution statement: (1) first guide-rated sensitivity dataset for Pakistani mountain POIs, (2) tiered disclosure model with a safety-focused metric, (3) closed-loop comparison of disclosure policies. Point (1) is the most defensible, since it is a concrete artifact.
- Honest limit: without deployment, the project cannot show places were actually protected. It can only show agreement with guides and better simulated outcomes.
- Product implication: Unmapped's "surface hidden spots" pitch conflicts with this research unless reframed as "reveal responsibly".

### Gaps
- Actual achievable guide count and inter-rater agreement are unknown; a pilot of about 30 POIs should come first.
- University ethics process and timing not checked.
- Instagram or TikTok scraping for mention features has platform-terms risk not investigated here.
- Conflict-sensitive labels need a defined authoritative source. Students should not assess security themselves.

## 6. Exactly what is already published, so that the gap claim is safe?

### Takeaway
A narrow gap claim is defensible, provisionally: no found work learns POI-level disclosure tiers from local guides' sensitivity ratings and tests them in a closed-loop visitor-pressure simulation for a low-data mountain region. This rests on absence of evidence from web searches and needs a manual database check before going into a proposal.

### Cited Findings
**Closest matches and what they do not do**

| Work | Does | Does not do (as far as checked) |
|---|---|---|
| [TRACE, FT](https://arxiv.org/html/2604.14223) | Sustainable nudging; names new-hotspot risk | Capacity limits, disclosure control, community input |
| [Multistakeholder review, FT](https://arxiv.org/html/2508.20496) | Maps goals, urges participation | No model or system |
| [SmartSustain, S](https://arxiv.org/abs/2510.17355) | CO2e, popularity, seasonality for city trips | Place-level harm, not visible in snippet |
| [Collab-Rec, S](https://arxiv.org/html/2508.15030) | Agents balancing popularity and sustainability | Not opened; check |
| [SCAIR, S](https://arxiv.org/pdf/1909.07775) | Crowd-aware itineraries | Known-capacity venues; no disclosure |
| [Digital overtourism, S](https://www.tandfonline.com/doi/full/10.1080/13683500.2026.2654066) | Audits AI concentration | Audit, no intervention (per snippet) |
| [iNaturalist obscuring, S](https://help.inaturalist.org/en/support/solutions/articles/151000233080-how-does-inaturalist-protect-the-locations-of-sensitive-species-) | Coordinate obscuring by species list | Species, not tourist places |
| [Swat stressors, S](https://www.sciencedirect.com/science/article/abs/pii/S0959652625015483) | Ecological evidence; suggests geofenced quotas | Not a recommender (per snippet) |
| [Driftscape, S](https://www.driftscape.com/post/indigenous-storytelling-map-tourism-apps) | Vendor geofencing and vulnerability matrix | Manual; not research, but shows the idea exists in practice |

**Queries tried** (all via web search): overtourism-aware POI recommendation; capacity-constrained crowd-aware itineraries; geotagging harm and "secret spots"; classifier or disclosure control for sensitive POIs with location coarsening; sacred-site recommendation and data sovereignty; feedback-loop simulation of hidden gems; archaeological disclosure with ML; biodiversity obfuscation.

### Inferences
**Claims that appear safe:** recommenders in this domain rarely address capacity at fragile unmanaged sites; no Pakistan mountain POI sensitivity dataset was found.

**Claims not to make:** "first sustainable tourism recommender"; "first capacity-aware planner"; "first to obscure sensitive locations"; "social media caused the damage in Kumrat"; "our system protects places" (without deployment evidence).

**Suggested wording:** "To our knowledge, based on searches of [databases and date], no prior work learns location-disclosure levels for points of interest from local experts' harm ratings."

### Gaps
Before relying on the claim, the team should search Scopus, Google Scholar, ACM DL and DBLP manually using terms such as: "location disclosure" tourism recommender; "sensitive destination" recommendation; "do not recommend" tourism; "responsible disclosure" places; "geoprivacy" tourism attractions; "fragile destination" recommender; "community consent" recommender; "local knowledge" POI verification; and "dark tourism" or "undertourism" variants. Also open the two 403 papers through university library access, and check recent RecSys, FAccT and ICTD programmes. Korean, Chinese and Indian-Himalaya work may hold close matches this search missed.
