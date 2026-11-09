# Route hints to map regions, and offline on-device AI: research gaps for Unmapped

Search date: 2026-11-10. About 18 searches and fetches were run.

Evidence labels used below:
- [FULL] = first 100,000 of 140,903 characters of the paper were read through a fetch tool.
- [ABSTRACT] = the arXiv abstract page was read.
- [SNIPPET] = only a search-result excerpt or summary was seen. Verify before citing.
- [ABSENCE] = the claim rests only on failing to find something.

Limit on all gap claims: searching was done with a general web search tool. Google Scholar, Scopus, ACM DL and Web of Science were not searched directly. No SIGSPATIAL, GIScience or MobiSys proceedings were browsed. Every "not found" is provisional.

## Q1. What 2024-2026 work georeferences relative or time-based descriptions? Does any use isochrones, road networks, elevation, probabilistic regions, or code-mixed/South Asian text?

### Takeaway
Georeferencing relative descriptions with LLMs is active, but the papers read are mostly biodiversity records in English or Spanish and output points or point-error scores. No paper found turns a spoken travel-time phrase into a calibrated region on a road network and terrain. Taking "within 30 minutes" to an isochrone is already a product feature, so an isochrone alone is not the novelty.

### Cited Findings
- arXiv 2512.14228 (Fernando, Ranathunga, Stock, Prasanna, Jones; Dec 2025): fine-tunes an LLM with QLoRA on complex relative locality descriptions. It places an average of 65% of records within 10 km; best case New York, 85% within 10 km and 67% within 1 km. [ABSTRACT] — [arXiv](https://arxiv.org/abs/2512.14228)
- Same paper: Mistral-7B with QLoRA, trained on a single 24 GB A100 GPU. Data are GBIF records from New Zealand, USA, Australia (English) and Mexico (Spanish). Output is a coordinate pair. Travel time is not mentioned. "By road" appears only inside example text such as "about 4 km by road NW of Mataroa", not as a modelling feature. Altitude was not used. The authors state the model "currently lacks a measure of the associated uncertainty". [FULL, last 40,903 characters unread] — [arXiv HTML](https://arxiv.org/html/2512.14228v1)
- A journal version appears to exist under an IJGIS-series DOI. [SNIPPET] — [Taylor & Francis](https://www.tandfonline.com/doi/pdf/10.1080/13658816.2026.2613291)
- arXiv 2507.08575 (Wijegunarathna, Stock, Jones; Jul 2025): a multi-modal model reads maps alongside locality text, zero-shot, with about 1 km average error on a small manually annotated set. The abstract does not mention time, isochrones, road networks, elevation or regions. [ABSTRACT] — [arXiv](https://arxiv.org/abs/2507.08575)
- arXiv 2608.06884 (Fernando et al.; Aug 2026, accepted to COSIT 2026): infers locations of place names missing from gazetteers, using repeated mentions and inverted spatial relation terms in New Zealand herbarium records. Probabilistic inference gave 1.43 km median error, LLM 1.80 km. The abstract reports point-error metrics and does not describe a region output, travel time, roads or elevation. [ABSTRACT] — [arXiv](https://arxiv.org/abs/2608.06884); [COSIT PDF](https://drops.dagstuhl.de/storage/00lipics/lipics-vol393-cosit2026/LIPIcs.COSIT.2026.11/LIPIcs.COSIT.2026.11.pdf)
- Guo, Liu and Wieczorek (2008, IJGIS) treat a locality as a probability distribution, modelling uncertainty in reference objects and spatial relations. This is the main prior art for "probabilistic region"; no road network or LLM appeared in what was seen. [SNIPPET] — [PDF](https://faculty.ucmerced.edu/qguo/publications/IJGIS_ProbUncertainty_Guo.pdf)
- LocalityLens (GitHub) keeps the LLM away from coordinates and applies deterministic geodesy, a gazetteer and uncertainty rules for specimen records. It is the same design pattern as the planned Unmapped pipeline, but it is a tool and not a paper. [SNIPPET] — [GitHub](https://github.com/professor3333/LocalityLens)
- TravelTime documentation says LLM interfaces can pass phrasing like "within 30 minutes of the office" to a travel-time service. This direction is search around a known origin. [SNIPPET] — [TravelTime docs](https://docs.traveltime.com/)
- Probabilistic isochrones under variable traffic are described in an industry guide (for example, 80% chance of arrival within 20 minutes). Blog source. [SNIPPET] — [Zors guide](https://www.zors.ai/blog/isochrone-maps-travel-time-guide)
- ReaGeo (2026) frames geocoding as generation with a distance-based RL reward, aimed at vague or implicit relative descriptions. Output appears to be point-style; not read in full. [SNIPPET] — [arXiv](https://arxiv.org/pdf/2604.21357)
- South Asian geocoding exists for delivery addresses: GeoIndia (EMNLP 2024 Industry) covers informal landmark addresses across Indian states [SNIPPET] — [ACL](https://aclanthology.org/2024.emnlp-industry.29.pdf). A Flipkart/IIT Bombay LLM system reports gains in accuracy within 100 m [SNIPPET] — [COLING 2025 Industry](https://aclanthology.org/2025.coling-industry.19.pdf). Delhivery's Naksha LLM is vendor marketing — [Delhivery](https://www.delhivery.com/maps).
- A 2025 systematic review of next-generation geocoding notes that colloquial descriptions require more complex spatial interpolation. [SNIPPET] — [arXiv](https://arxiv.org/pdf/2503.18888)
- "Bhugol": two searches found no paper or benchmark by this name. General benchmarks found instead include GeoBenchX, GeoAnalystBench and GeoBenchLLM, none shown to be India-specific. [SNIPPET] — [GeoBenchX](https://arxiv.org/abs/2503.18129); [GeoAnalystBench](https://arxiv.org/pdf/2509.05881); [GeoBenchLLM](https://arxiv.org/abs/2608.07411)
- DEM-based travel-cost modelling calibrated on recorded journeys exists, for example slope-based costs fitted to 18th-19th century traveller itineraries in Egypt. It reconstructs routes and does not parse language to locate places. [SNIPPET] — [JCAA](https://journal.caa-international.org/articles/10.5334/jcaa.67)

### Inferences
- The Fernando/Stock/Jones line is the main competitor. Their stated lack of uncertainty is a safe, directly citable motivation.
- The likely contribution is the inverse problem: from anchor plus spoken duration plus direction to a probability over road segments, using elevation and calibrated against real drives. The parts all exist. The defensible novelty is the combination, the language, and the calibration data.
- A reviewer may call this "just an isochrone plus a parser". The study must show that the probabilistic terrain-aware model beats a plain isochrone and a circle.

### Gaps
- Bhugol could not be identified. The caller should supply a URL or author name, or drop it from the citation list.
- GeoLLM-family work was not separately searched, beyond the papers above.
- The full text of 2507.08575, 2608.06884 and ReaGeo was not read. Time-phrase handling inside those bodies cannot be excluded.

## Q2. Is there prior work on route descriptions in Urdu, Hindi or other South Asian languages, spatial-relation datasets (upar, neeche, aagay, peechay), or Urdu-Roman toponym linking?

### Takeaway
A Roman Urdu map-navigation intent and slot dataset exists, so "Roman Urdu navigation NLU" is not new. No dataset of colloquial spatial relations grounded to map locations was found, and no Urdu-specific toponym linking paper was found. Both are [ABSENCE] claims.

### Cited Findings
- "Natural language understanding of map navigation queries in Roman Urdu by joint entity and intent determination" (PeerJ CS) has 21 intent labels and 29 slot labels in IOB format. The aim is query understanding, not locating a place from a relative hint. [SNIPPET; the PeerJ page returned 403 when fetched] — [PeerJ](https://peerj.com/articles/cs-615/); [PubMed](https://pubmed.ncbi.nlm.nih.gov/34395860/)
- Hindi-Urdu Adposition and Case Supersenses v1.0 annotates adpositions and case, the layer where many spatial meanings sit. Contents were not confirmed. [SNIPPET] — [arXiv](https://arxiv.org/pdf/2103.01399)
- A linguistic dissertation on South Asian spatial markers reports Urdu/Hindi "se" can carry both ablative and perlative meanings. This is relevant to "Malam Jabba se". [SNIPPET] — [Academia.edu](https://www.academia.edu/68303078/Spatial_Expressions_and_Case_in_South_Asian_Languages)
- STHAL (ICON 2020) gives an annotated dataset of location mentions in Indian tweets, best F1 72.49% with BERT. Whether directional words are annotated was not shown. [SNIPPET] — [ACL preview](https://preview.aclanthology.org/setup/2020.icon-main.52)
- HeGeL is a Hebrew text geolocation dataset with direction-based descriptions, a usable design template for a low-resource language. [SNIPPET] — [arXiv](https://arxiv.org/pdf/2307.00509)
- Symphonym (Jan 2026) maps toponyms from 20 writing systems into a shared phonetic embedding, using a lightweight student network. Whether Urdu is one of the 20 was not confirmed. [SNIPPET] — [arXiv](https://arxiv.org/abs/2601.06932v1)
- Sagi et al. compare transliteration and phonetic approaches for cross-language toponym matching. [SNIPPET] — [Haifa CRIS](https://cris.haifa.ac.il/en/publications/utilizing-phonetic-similarity-for-cross-source-and-cross-language/)
- Roman Urdu/Urdu transliteration with transformers reached Char-BLEU 96.37 for Urdu to Roman Urdu. [SNIPPET] — [ACL LoResMT 2025](https://aclanthology.org/2025.loresmt-1.13/)

### Inferences
- A small corpus of spatial-temporal route hints, each grounded to a true map location, would be a new resource if the absence holds. It is the strongest asset for publication.
- "Upar" may mean uphill, further along the road, or north, so a sense-disambiguation label is itself a research question. This is the researcher's reading and has not been tested.
- Toponym linking alone is likely a thin contribution because Symphonym-style methods can be applied directly. It works better as a component with a Swat/Galiyat gazetteer test.

### Gaps
- No dedicated search covered Pashto, the other likely local language in Swat.
- Whether the PeerJ dataset is public, and its size, could not be confirmed.

## Q3. What is the state of small on-device LLM/NER/retrieval for Urdu or low-resource languages? Has offline travel assistance in remote areas been studied?

### Takeaway
General on-device LLM measurement is well covered, and so is low-resource small-model training. No study was found combining Roman Urdu with quantized on-device NER or intent. No peer-reviewed evaluation of an offline assistant for travellers in remote areas was found. Both are [ABSENCE] claims.

### Cited Findings
- PocketLLM: offline Android assistant with local inference and RAG, tested on a Snapdragon 700-series phone with 200 queries, 91.5% intent accuracy. This directly reduces novelty of "offline RAG assistant on Android". [SNIPPET] — [ResearchGate](https://www.researchgate.net/publication/404533669_PocketLLM_A_Privacy-Preserving_Offline_AI_Assistant_with_On-Device_LLM_Inference_and_Retrieval-Augmented_Generation_on_Android)
- MobileLLM-R1: sub-billion reasoning models benchmarked on Galaxy S22 with ExecuTorch and 4-bit weights. Larger models hit out-of-memory errors at long contexts. [SNIPPET] — [arXiv](https://arxiv.org/pdf/2509.24945)
- Kakugo (Jan 2026): a pipeline builds small models for 54 low-resource languages at under $50 per language. The abstract does not name Urdu or mention phones. [ABSTRACT] — [arXiv](https://arxiv.org/abs/2601.14051)
- Urdu intent detection with a RoBERTa-small-Urdu pipeline exists; no on-device deployment was seen. [SNIPPET] — [arXiv](https://arxiv.org/pdf/2505.07857)
- First Roman Urdu IR dataset and baseline, 2025. [SNIPPET] — [ACL LowResNLP](https://aclanthology.org/2025.lowresnlp-1.9/)
- SmartBench covers Chinese smartphone assistant tasks, not travel. [SNIPPET] — [arXiv](https://arxiv.org/pdf/2503.06029)
- Earlier measurement of a quantized LLM on iPhones looked at thermal effects and speed. [SNIPPET] — [arXiv](https://arxiv.org/pdf/2312.12472)
- Offline hiking assistants exist as products or hackathon entries (TrailMate, TrailSense), with no evaluation seen. TrailSense uses offline trail graphs, GPS and local routing, with cloud escalation. [SNIPPET] — [Product Hunt](https://www.producthunt.com/products/trailmate); [AI Tinkerers](https://dubai.aitinkerers.org/hackathons/h_DRGnrtIWaG8/entries/ht_gLH4vSSnyzQ)
- Anecdotal only: Gemma3-270M on a MediaTek 7300 phone was reported at 450-900 ms and 350-450 MB peak RAM. This came from the summary of a single developer write-up with no methodology, and its URL could not be isolated from the results, so do not cite it.

### Inferences
- "Offline assistant" is crowded as a product idea. A generic offline RAG app is unlikely to be a research contribution.
- A narrow parser (slots, not generation) fits low-end phones far better than a chat LLM and avoids generating unsafe route advice.

### Gaps
- No Urdu-specific latency or memory benchmark was found.
- A measurement study covering 22 models on 4 devices appeared in results, but its full details and a reliable link were not obtained.
- Real-world GPS, connectivity and battery conditions in Swat or Galiyat were not researched.

## Q4. Could students train a small mobile model and evaluate on low-end Android? What is publishable? Candidate ideas

### Takeaway
Yes. The recommended study is Candidate 1, with Candidate 2's parser shipped as its offline component. Candidate 2 alone is likely a workshop-level engineering paper. Candidate 3 is a backup resource paper. These are judgments from the evidence above.

### Cited Findings
- Student-scale compute precedent: 2512.14228 fine-tuned Mistral-7B on one 24 GB GPU. Candidate 1 needs far less. — [arXiv HTML](https://arxiv.org/html/2512.14228v1)
- Precedent for a small student-teacher design for names across scripts: Symphonym. [SNIPPET] — [arXiv](https://arxiv.org/abs/2601.06932v1)
- Precedent for intent and slot labels in Roman Urdu navigation, reusable as a baseline. [SNIPPET] — [PeerJ](https://peerj.com/articles/cs-615/)
- Precedent for calibrating terrain travel models against recorded journeys. [SNIPPET] — [JCAA](https://journal.caa-international.org/articles/10.5334/jcaa.67)

### Inferences

**Candidate 1 (recommended): From spoken travel-time hints to calibrated probability regions**
- Plain idea: read "Malam Jabba se 20 min upar", then shade the road stretches where the place probably is, with an honest confidence level.
- Why interesting: spoken durations are biased and vary by vehicle, slope and speaker. Existing georeferencers output points and have no uncertainty measure.
- Evidence unstudied: 2512.14228 [FULL], 2507.08575 and 2608.06884 [ABSTRACT] show no travel-time, road or elevation modelling; Guo 2008 [SNIPPET] has probability but no road network seen; TravelTime [SNIPPET] handles forward queries only. The exact combination is [ABSENCE] after four differently worded searches.
- Safe claim wording: "To our knowledge, no prior work calibrates code-mixed travel-time expressions into probability regions over road networks and terrain." Avoid "first".
- Feasibility: moderate. Uses OSM roads, a public DEM, and routing that is already deterministic, which matches the project rule that LLMs never produce coordinates. OSM completeness in these areas is unverified.
- Model to train: (a) a small Roman Urdu/Urdu slot parser for anchor, amount, unit, direction, vehicle; (b) a speed and bias model, such as gradient boosting or a mixture density network, predicting a time distribution per road segment from slope, road class and season.
- Data: 300-800 hints with known true locations, from locals, drivers, guides and travel posts, plus GPS-logged drives on key corridors. These numbers are a planning estimate.
- Evaluation: hold out by region (train Swat, test Galiyat). Compare with circle radius, plain isochrone, isochrone without slope, and a point LLM. Metrics: coverage of the 50% and 90% regions, region area, log-likelihood of the true segment, and distance error for the top prediction.
- Risk: high for data collection, since ground truth needs field effort. Also, a reviewer may see it as simple. Mitigate by starting collection early and showing the terrain model has measurable gain. If slope gives no gain, report that honestly as a finding.

**Candidate 2: Tiny Roman Urdu route-hint parser on low-end Android**
- Plain idea: a model of a few megabytes understands typed hints with no network.
- Why interesting: spelling variation is large in Roman Urdu and low-end phones have tight memory.
- Evidence unstudied: no quantized Roman Urdu NER or intent evaluation found [ABSENCE]. The PeerJ work shows the task itself is not new, and PocketLLM shows offline intent on Android is not new.
- Feasibility: high. Train a character CNN or BiLSTM-CRF against a quantized small transformer, export to TFLite or ONNX.
- Evaluation: F1 per slot, robustness to spelling noise, cold-start time, latency, peak RAM, model size, battery, on 2-3 phones of 2-4 GB RAM.
- Risk: novelty is modest alone. Publishable as a workshop or regional paper, and best as the engineering chapter of Candidate 1.

**Candidate 3: Grounded spatial-hint corpus and sense labels (backup)**
- Plain idea: a public dataset of upar, neeche, aagay, peechay and time phrases, each linked to the map.
- Evidence unstudied: no such dataset found [ABSENCE]; nearest are PeerJ, STHAL, HeGeL.
- Feasibility: high, but is largely produced anyway by Candidate 1.
- Model: sense classifier for "upar" and similar terms. Evaluation: agreement between annotators, classifier F1 by region.
- Risk: a dataset alone may not satisfy the university's self-built-model requirement unless the classifier is included.

**Not recommended as the main claim:** a general offline trip-replanning LLM. PocketLLM and hiking products already occupy the general space, and generated safety advice with no network has high harm potential.

### Gaps
- No venue acceptance rates or specific 2027 deadlines were researched.
- The size of model that fits real low-end Pakistani phones needs testing on the devices themselves.

## Q5. Exactly what is already published, so that the gap claim is safe?

### Takeaway
Claim only the intersection. Relative georeferencing, probability for localities, isochrones, Roman Urdu navigation intents, cross-script toponym matching and offline Android assistants all exist separately. The gap claim must stay conditional on a manual Scholar check.

### Cited Findings
- Already published, do not claim: LLM georeferencing of relative descriptions — [2512.14228](https://arxiv.org/abs/2512.14228).
- Already published: map-assisted text georeferencing — [2507.08575](https://arxiv.org/abs/2507.08575).
- Already published: probabilistic inference for missing place names from spatial relation terms — [2608.06884](https://arxiv.org/abs/2608.06884).
- Already published: probability distributions for localities — [Guo et al.](https://faculty.ucmerced.edu/qguo/publications/IJGIS_ProbUncertainty_Guo.pdf).
- Already in products: language to isochrone — [TravelTime](https://docs.traveltime.com/).
- Already published: Roman Urdu navigation intent and slots — [PeerJ](https://peerj.com/articles/cs-615/).
- Already published: cross-script phonetic toponym matching — [Symphonym](https://arxiv.org/abs/2601.06932v1).
- Already published: offline Android assistant with RAG and intent — [PocketLLM](https://www.researchgate.net/publication/404533669_PocketLLM_A_Privacy-Preserving_Offline_AI_Assistant_with_On-Device_LLM_Inference_and_Retrieval-Augmented_Generation_on_Android).
- Novelty queries run for the core idea: LLM + travel time + road network + uncertainty; language + isochrone + minutes + vague spatial; minutes/hours walk + DEM + itinerary geocoding; colloquial upar/neeche + code-mixed geolocation. None returned a direct match. The first of these said so explicitly, with only a patent on the travel-time side — [patent](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11892308).

### Inferences
- Novelty verdict for the time-hint idea: probably unstudied as a combined problem, moderate confidence, resting on absence of evidence. It is not a new building block.
- For the two areas: Area A has a fresh, publishable study. Area B has one only when narrowly tied to Area A's parser and measured on real low-end phones.

### Gaps
Manual checks needed before the claim is written into a proposal:
- Google Scholar forward citations of 2512.14228 and Guo et al. 2008.
- Scholar and ACL Anthology for "travel time expression", "temporal distance expression", "time-distance" and "minutes away" geoparsing.
- SpatialEval or spatial-language workshops at ACL/EMNLP, SIGSPATIAL 2025-2026 and GIScience 2025-2026 proceedings.
- Search-and-rescue location modelling, which was not searched and may have related terrain-based probability maps.
- Chen et al. 2017, "Geo-referencing Place from Everyday Natural Language Descriptions", appeared in results but was not read — [arXiv](https://arxiv.org/pdf/1710.03346).
