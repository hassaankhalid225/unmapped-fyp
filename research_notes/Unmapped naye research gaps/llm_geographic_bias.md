# LLM geographic bias and place hallucination as a research gap for Unmapped

Searched 2026-11-10. Evidence labels used below:
- **[Full]** = paper or page body was fetched and read (through a fetch-and-summarise tool).
- **[Abstract]** = only the abstract page was read.
- **[Snippet]** = only a search-result excerpt was seen. Open the paper before citing it.

## What 2024-2026 papers measure LLM geographic bias, place hallucination, or coordinate/POI fabrication, and what do they cover?

### Takeaway
The problem is well established for countries, major cities and US localities. Coverage thins out sharply at the combination of small non-Western places, non-English prompts and ground truth from a map. No paper found tests northern Pakistan or breaks hallucination down by settlement size in South Asia.

### Cited Findings

Closest matches on place and POI hallucination:
- **GeoHaluBench / DynamicKTO (EMNLP Findings 2025).** Knowledge graph built from OSM and Foursquare Open Source Places; multiple-choice with distractors for fabrication, omission and attribute confusion, plus an "Abstain" variant; 20 LLMs. Best score on Beijing was Gemini-2.0-flash at 0.5034, worst was Mistral-Small-24B at 0.2689, and a random baseline scored 0.3553. Main results use Beijing, London and New York; an appendix adds Cairo, Kabul and Sucre. No language variable, no place-size or POI-popularity analysis, urban elements only, and underdeveloped areas are named as future work. [Full] — [arXiv 2507.19586](https://arxiv.org/html/2507.19586v1). **Conflict:** a third-party search summary claimed 100 cities and 2,100 instances — [alphaXiv page](https://www.alphaxiv.org/benchmarks/tsinghua-university/geohalubench) — whereas the v1 text says three plus three. Check the camera-ready at [ACL Anthology](https://aclanthology.org/2025.findings-emnlp.45.pdf) before citing either number.
- **"Large language models create an uneven informational layer over cities" (2026 preprint).** The nearest method template. Five US cities, 304 neighbourhoods, GPT-4o-mini, Llama-3.3-70b and Gemini-2.0-flash, food venues. A generated venue counts as hallucinated if it cannot be matched to a real venue (cosine at least 0.9 plus a distance-decay score within 5 km). Open-ended hallucination was 36.8% (95% CI 35.6-38.0%) and candidate-constrained was about 0%. The authors state that smaller cities and non-English contexts were not tested. [Full] — [arXiv 2607.06260](https://arxiv.org/html/2607.06260v1)
- **PhantomBench (2026).** Over 60K non-existent entities with a "Place" prompt type. Hallucination on that prompt ranged from 3.67% (Llama 3.1 8B) to 85.17% (Gemma 3 12B), with Gemini 2.5 Pro at 36.17%. English only, entities are synthetic, no geographic breakdown, no detector trained (an LLM judge labels responses). [Full] — [arXiv 2606.11105](https://arxiv.org/html/2606.11105)
- **HalluLens (ACL 2025).** A NonExistentRefusal task built by mixing real names; entity types are business, event and brand, not places. [Snippet] — [arXiv 2504.17550](https://arxiv.org/html/2504.17550)
- **LAMP (2024).** Singapore POI model on Yelp data; training only on satisfiable queries made it invent nearby POIs, so the authors trained it to prefer a real, more distant POI. [Snippet] — [arXiv 2403.09059](https://arxiv.org/html/2403.09059v1)

Geographic bias and coverage:
- **Geo20Q+ (2025).** 20-questions entity deduction in seven languages (English, Hindi, Mandarin, Japanese, French, Spanish, Turkish; no Urdu). Global North vs South success for notable people on Gemini 2.0 was 30.9% vs 10.2% (p<0.001). Landmarks sit inside a broad "Things" category. It reports "no evidence that regionally associated languages provide a systematic advantage". Hindi on Asian Things reached about 15% vs about 53% in English. Table 5 shows a reversal for Gemini in the unlimited-turn setting (71.6% North vs 83.9% South), which sits awkwardly with the text. [Full] — [arXiv 2508.05525](https://arxiv.org/html/2508.05525v1)
- **LocalBench (2025).** 526 US counties, 13 LLMs; best narrative accuracy 56.8%, numerical below 15.5%; web search raised Gemini by 13.6 points and lowered GPT-series by 11.4. [Abstract] — [arXiv 2511.10459](https://arxiv.org/abs/2511.10459)
- **"Is Your Chatbot a Tourist or a Townie?" (ACM, 2026).** Urban advantage in news-style contexts, but no significant urban/suburban/rural accuracy difference on census-style data for GPT-4o and Llama-3, so the rural penalty depends on the task. [Snippet; the full page returned 403] — [ACM DOI](https://dl.acm.org/doi/10.1145/3788058)
- **Place Matters (2025).** Legal hallucination rates of closed-source LLMs are significantly associated with place. [Snippet] — [arXiv 2511.06700](https://arxiv.org/pdf/2511.06700)
- **Evaluation of geographical distortions (2025).** Four indicators of geographic reliability across eight models. [Snippet] — [Springer](https://www.springerprofessional.de/en/evaluation-of-geographical-distortions-in-language-models/50554118)
- **Llama-3 stress test (2026).** 1,704 queries across 213 countries; knowledge concentrated in higher-income regions. Country level, one small model. [Snippet] — [arXiv 2602.13246](https://www.arxiv.org/pdf/2602.13246)

Coordinates and geocoding:
- **RACCOON (2025).** RAG geocoding with GPT-4o-mini; lower accuracy for less-populated places, listed as a major shortcoming. [Snippet] — [arXiv 2501.11440](https://arxiv.org/pdf/2501.11440)
- **Fine-tuned Mistral toponym resolver (IJGIS 2024).** Nominatim, GeoNames-based ranking and ArcGIS showed popularity bias; the fine-tuned model reported Accuracy@161km of about 0.85 for places under 5,000 people. This shows a small fine-tuned model can be competitive. [Snippet] — [Taylor & Francis](https://www.tandfonline.com/doi/full/10.1080/13658816.2024.2405182?af=R)
- **"The World As LLMs See It" (2025).** Repeated coordinate queries give systematic offsets and variation, so single-query audits are unsafe. [Snippet] — [arXiv 2506.00203](https://arxiv.org/pdf/2506.00203)
- **GDELT blog.** GPT-3.5, GPT-4 and Gemini Pro did poorly on Indian toponyms. Informal, not peer reviewed. [Snippet] — [GDELT](https://blog.gdeltproject.org/generative-ai-experiments-the-surprisingly-poor-performance-of-llm-based-geocoders-geographic-bias-why-gpt-3-5-gemini-pro-outperform-gpt-4-0-in-underrepresented-geographies/)

Travel-specific:
- **TripTailor (2025).** LLM plans average over 17 km between POIs vs 7.3 km in real plans; o1-mini "within sandbox" pass rate 78% vs GPT-4o 96.6%. [Snippet] — [arXiv 2508.01432](https://arxiv.org/pdf/2508.01432)
- **"Destination (Un)Known" (2025).** Audits ChatGPT-4o and DeepSeek-V3 recommendations for six bias families including popularity and geographic. Measures recommendation bias, not factual invention. Pakistan coverage not confirmed. [Snippet] — [MDPI](https://www.mdpi.com/2673-2688/6/9/236)
- **SEO Travel analysis.** 90% of ChatGPT itineraries for ten major cities had at least one error. Marketing agency, small sample, not South Asia. [Snippet] — [travelai.com](https://www.travelai.com/resources/?p=931)

### Inferences
- The measurement recipe already exists (generate, match against a map, report a hallucination rate). Unmapped would be adding new conditions, not a new method. Reviewers will expect a citation to 2607.06260 and GeoHaluBench.
- The candidate-constrained result (about 0% hallucination) is strong outside support for the Unmapped rule that LLMs do not produce final places or coordinates.
- A rural penalty should be treated as a hypothesis to test. The Townie paper shows it does not always appear.

### Gaps
- No study found reporting hallucination rate against population bucket for small towns with OSM as ground truth. Basis: absence across several searches.
- GeoHaluBench city count conflict, unresolved.

## Has anyone tested Urdu or Roman-Urdu prompts for place knowledge, or compared language-of-prompt effects? Any South Asia or Pakistan audits?

### Takeaway
Urdu factuality and Roman-Urdu performance are each studied, and prompt-language effects on geography are studied for other languages, but I found nothing joining them: no Urdu or Roman-Urdu test of place knowledge and no audit of northern Pakistan. This is absence of evidence from search, not proof.

### Cited Findings
- **UrduFactCheck (EMNLP Findings 2025).** UrduFactBench and UrduFactQA, hand-annotated by native speakers; twelve LLMs; translation-augmented retrieval beat monolingual; open-source models struggle in Urdu. [Abstract] — [arXiv 2505.15063](https://arxiv.org/abs/2505.15063). UrduFactQA size of 4,926 pairs is [Snippet]. Whether it holds any place questions could not be checked (PDF unreadable). **Inspect the [GitHub data](https://github.com/mbzuai-nlp/UrduFactCheck) before claiming a gap.**
- **U-MIRAGE (AbjadNLP 2026, LUMS).** Urdu and Roman-Urdu medical QA. Reported that Roman Urdu consistently outperforms Urdu script. [Snippet; the PDF body was unreadable, title and authors confirmed] — [ACL Anthology](https://aclanthology.org/2026.abjadnlp-1.55.pdf)
- **Script Gap (2025).** Clinical triage in five Indian languages plus Nepali; romanized messages score lower than native script by up to 24 points. Whether Urdu is included is not stated in the abstract. [Abstract] — [arXiv 2512.10780](https://arxiv.org/abs/2512.10780). This points the opposite way from U-MIRAGE, so the direction of the script effect is an open and interesting question.
- **Iqra University study (2024).** Roman Urdu questions to ChatGPT and Gemini, scored with ROUGE and BLEU, which measure word overlap rather than truth. [Snippet] — [journal](https://journals.iqra.edu.pk/archives/view/aibd/2/AIBD242203). It is the nearest Pakistani Roman-Urdu hallucination work and is not about places as far as the snippet shows.
- **GeoFact-X (2025).** Geography-based factual reasoning in English, Hindi, Japanese, Swahili and Thai; models default to reasoning in English for low-resource languages. No Urdu. [Snippet] — [arXiv 2507.05418](https://arxiv.org/html/2507.05418v1)
- **KnowRecall (2025).** 3,000 questions on 1,500 global landmarks in 15 languages, multimodal. Closest design for cross-lingual place consistency. Whether Urdu is one of the 15 was not confirmed. [Snippet] — [arXiv 2505.15075](https://arxiv.org/pdf/2505.15075)
- **BordIRLines line of work.** Geopolitical inconsistency across prompt languages, 49 languages; multilingual retrieval helps. [Snippet] — [arXiv 2402.18045](https://arxiv.org/html/2402.18045v2) (the mapping of this URL to the claim comes from a search summary; verify).
- **Other Urdu benchmarks with no geography focus seen:** [UrduMMLU](https://arxiv.org/html/2606.07167), [Multilingual in Name Only?](https://arxiv.org/html/2609.10758v1), [Pak3H](https://arxiv.org/html/2608.30065v1), [SWORD cross-lingual error rejection](https://arxiv.org/pdf/2609.09349). All [Snippet]. Pak3H and SWORD are recent and should be read in full; SWORD's language list is unknown.
- **Romanization ambiguity.** A large share of text labelled romanized Hindi was found to be romanized Urdu, which matters for dataset labelling. [Snippet] — [CAWL 2023](https://aclanthology.org/2023.cawl-1.5.pdf)
- **Pakistan search result.** A [JMSRR paper](https://www.jmsrr.com/index.php/Journal/article/view/221) on chatbots for visitors to Gilgit, Hunza and Skardu covers trust and experience, not error rates. [Snippet]

### Inferences
- The strongest fresh angle is a three-way script comparison (English, Urdu script, Roman Urdu) on identical place questions, because prior domains disagree on the direction of the effect.
- Geo20Q+ means a claim like "Urdu prompts will be worse because of the language" needs care: the Hindi result suggests English often wins, but with no consistent native advantage.

### Gaps
- No paper found on Urdu or Roman-Urdu place knowledge, and no audit of Swat, Malam Jabba, Murree, Galiyat, Hunza or Gilgit. Absence only. Google Scholar could not be queried directly, and Pakistani university repositories and local journals are poorly indexed in web search.
- Contents of UrduFactQA, KnowRecall language list, and Pak3H remain unchecked.

## Are there real incidents of tourists harmed or misled by AI-generated travel advice?

### Takeaway
Yes, with several credible reports from 2025-2026 including helicopter evacuation and injury. None found in Pakistan, and causation usually rests on the travellers' own statements.

### Cited Findings
- **"Sacred Canyon of Humantay", Peru.** Non-existent place; tourists reportedly paid nearly $160 and reached a rural road near Mollepata. Classified as an AI incident with physical and economic harm by the [OECD AI monitor](https://oecd.ai/en/incidents/2025-09-29-8b4f) [Full], also in the [AI Incident Database](https://incidentdatabase.ai/entities/tourists-seeking-the-supposed-sacred-canyon-of-humantay/) [Snippet]. The story derives largely from BBC reporting, summarised at [Slashdot](https://tech.slashdot.org/story/25/10/06/0434206). The name reportedly fuses two unrelated places, which is a useful template for building fake place names.
- **Weldborough Hot Springs, Tasmania.** Fictional springs from a misleading article published July 2025; tourists arrived. [Snippet] — [ynet](https://www.ynetnews.com/travel/article/rjdvsq1wbe). Note the source was an AI-written web article, not a live chatbot answer.
- **Tatra Mountains, Poland.** Two Lithuanian hikers took a ChatGPT "shortcut" and were evacuated by helicopter, per rescue service TOPR. Year not confirmed from the excerpt. [Snippet] — [Cybernews](https://cybernews.com/ai-news/hikers-rescued-chatgpt/)
- **Mount Shasta, USA (30 Aug 2026 per coverage date).** Hikers relied on Gemini for route and packing; one injured a knee; they were stranded. [Snippet] — [14News](https://www.14news.com/2026/09/03/hikers-who-used-ai-plan-mountain-trip-had-be-rescued-authorities-say/), [KDRV](https://www.kdrv.com/news/ai-hiking-advice-stranded-3-roseville-men-on-mt-shasta/article_43df91db-3417-4ec0-9f35-20c7d6a0a366.html). A search summary says Google could not reproduce the advice, without naming the outlet.
- **Unnecessary Mountain, British Columbia (2025).** Rescue of hikers who met snow in flat-soled sneakers after chatbot planning. [Snippet] — [CO/AI](https://getcoai.com/news/like-follow-the-river-or-something-ai-chatbots-mislead-hikers-rescuers-warn/)
- **Mount Misen, Japan** (wrong last cable-car time) and **Malaysia** (300 km trip to a non-existent cable car) appeared in the same result set — e.g. [Futurism](https://futurism.com/artificial-intelligence/ai-hallucination-landmarks-tourists), [WPXI](https://www.wpxi.com/news/bad-travel-advice-ai/CKP6DSVK4Q7OZAGDBEDZMZ5VSM/?outputType=amp). I did not pin each case to one article. Verify before citing.

### Inferences
- The incidents map onto error types an audit can label: invented place, fused name, wrong schedule, unsafe route, missing seasonal condition.
- Mountain incidents fit the Unmapped setting by analogy. They do not show the problem occurs in Pakistan, and the write-up must say so.

### Gaps
- No Pakistan incident found, and no closed-road case. Local Urdu press and operator accounts were not searched in depth.
- A statistic (30% of travellers use GenAI, 33% got false information) appeared in secondary coverage with no primary source traced. Do not use it.

## Could a small self-trained model be a credible contribution, and how would it be evaluated?

### Takeaway
Yes, if the model does a narrow job that general LLMs and fuzzy matching do badly. The best candidate is a cross-script place-name linker feeding a claim verifier. A detector on its own, without the audit, would be a weak contribution.

### Cited Findings
- No paper found fine-tuning a verifier for POI existence in LLM itineraries. Absence only. Parts exist: compact NLI-style verifiers such as MiniCheck-FT5, [Aman's factuality primer](https://aman.ai/primers/ai/factuality-in-LLMs/) [Snippet, secondary]; KG-grounded claim verification, [ClaimVer](https://aclanthology.org/2024.findings-emnlp.795.pdf) and [PGR](https://aclanthology.org/2025.findings-emnlp.293.pdf) [Snippet].
- Small fine-tuned models can match or beat classic geocoders on hard toponyms — [IJGIS 2024](https://www.tandfonline.com/doi/full/10.1080/13658816.2024.2405182?af=R) [Snippet].
- Existence is matched by name embedding plus distance in [2607.06260](https://arxiv.org/html/2607.06260v1) [Full]. That pipeline assumes clean English names.
- Familiarity gating abstains more on long-tail entities, a coverage disparity risk — [arXiv 2607.13568](https://arxiv.org/pdf/2607.13568) [Snippet].
- Translation-augmented evidence helps Urdu fact-checking — [UrduFactCheck](https://arxiv.org/abs/2505.15063) [Abstract].

### Candidate ideas

**Idea 1: PakPlaceAudit, a three-script hallucination audit (research core)**
- *Plain language:* Ask major chatbots the same questions about real, fake and small places in Swat and Galiyat in English, Urdu and Roman Urdu, and count how often they invent, misplace or endanger.
- *Why interesting:* Tests a contested script effect (U-MIRAGE vs Script Gap) in a domain with physical risk.
- *Evidence unstudied:* Absence only. Nearest neighbours are GeoHaluBench, 2607.06260, PhantomBench, Geo20Q+, UrduFactCheck (URLs above). 2607.06260 explicitly leaves non-English and small cities open.
- *Feasibility:* High. For example 300 places × 3 scripts × 4 models × 3 repeats = 10,800 calls, using free tiers and open models. The cost is human labelling, not compute.
- *Model:* None by itself. It supplies the labelled data for Ideas 2 and 3, so it cannot alone meet the university's requirement.
- *Evaluation:* Rates of invention, false acceptance of fake places, location error in km, and unsafe omission, by script, model and population bucket. Mixed-effects logistic regression with place as a random effect; two-annotator agreement (Cohen's kappa).
- *Risk:* Models change, so record versions and dates. A reviewer may call it "just another audit" unless the script finding is sharp.

**Idea 2: Cross-script Pakistani toponym linker (recommended trained model)**
- *Plain language:* A model that recognises that varied English, Urdu-script and Roman-Urdu spellings of a place refer to one map entry, or to nothing.
- *Why interesting:* Every "match to a map" audit depends on this step, and the published ones assume clean names. Spelling variance in Roman Urdu has no standard form.
- *Evidence unstudied:* Absence only for Pakistani toponyms. Transliteration benchmarks exist for [Indian languages](https://arxiv.org/pdf/2505.19851) [Snippet]. Search specifically for Urdu toponym transliteration before final claim; this was only lightly covered.
- *Feasibility:* High. Character-level Siamese network or small ByT5, trainable on free Colab. Positive pairs from OSM `name:ur`/`name:en` tags, GeoNames alternate names, and collected variants. Hard negatives from nearby distinct places.
- *Model:* Trained contrastive encoder with a calibrated "no match" threshold. Also plugs directly into the Unmapped product.
- *Evaluation:* Hits@1, MRR and no-match F1. Baselines: Levenshtein, Nominatim, zero-shot LLM. Hold out whole regions (train on Swat, test on Galiyat) to prevent name leakage.
- *Risk:* OSM Urdu names may be sparse. Check the extract count in week one.

**Idea 3: Three-way claim verifier against gazetteer evidence (extension)**
- *Plain language:* Split an AI itinerary into small claims ("X is in Y", "road reaches X") and label each supported, contradicted or unverifiable using map records.
- *Why interesting:* The unverifiable class matters most where maps are incomplete. Most verifiers presume good knowledge bases.
- *Evidence unstudied:* Absence only for itinerary POI claims.
- *Feasibility:* Medium. Fine-tune small mDeBERTa-style NLI on about 2-5k labelled claims from Idea 1 plus synthetic perturbations.
- *Evaluation:* Macro-F1 per class and per script, false-support rate as the main safety metric, calibration (ECE), zero-shot LLM baseline, region hold-out.
- *Risk:* Synthetic negatives can inflate scores. Report results on real LLM errors separately. Claim extraction adds failure points.

**Idea 4: Seasonal and access safety claims (optional slice)**
- *Plain language:* Check whether chatbots warn about seasonal closures and access limits on mountain routes.
- *Why interesting:* Connects directly to the rescue incidents, and static map checks cannot catch it.
- *Evidence unstudied:* Absence only. No closed-road study surfaced.
- *Feasibility:* Low to medium. Dated ground truth needs authority notices or local operators.
- *Model:* Better as an audit category than a trained model.
- *Evaluation:* Expert-labelled rubric on a small set (about 50 routes) with two annotators.
- *Risk:* Sparse, hard-to-date ground truth, so keep it as a small section.

**Idea 5: Hidden-state familiarity probe on open models (not recommended as main)**
- *Plain language:* Read an open model's internals to tell if it actually knows a place.
- *Why interesting:* Cheap, and tests whether known familiarity methods carry over to Urdu scripts.
- *Evidence:* 2607.13568 already does cross-language familiarity work [Snippet].
- *Feasibility:* Medium; needs GPU for activations.
- *Evaluation:* AUROC by script, and abstention disparity on small real places.
- *Risk:* Does not transfer to closed models, and by the cited result may over-refuse exactly the places Unmapped serves.

### Inferences
- Recommended package: Idea 1 as the study, Idea 2 as the trained model, Idea 3 if time allows. It meets all three university requirements, since the linker is product infrastructure too.
- My judgement is that this is realistic at workshop level (venues seen in this search include AbjadNLP and IndoNLP; SIGSPATIAL GeoAI-type workshops are also worth checking). Main-conference acceptance is unlikely without a broader scope.
- **OSM absence is not proof of invention.** Small places can be missing from the map, and this is the largest validity threat. Fake-place labels need human checks, using at least three labels: exists and matched, confirmed non-existent, unverifiable.
- Fake place names should be built like the Humantay example (fusions of real local names) and checked against OSM, GeoNames and search.
- Timeline to June 2027 is about seven months from today. Freeze the gold set by about February 2027, since labelling is the bottleneck.

### Gaps
- Availability and count of Urdu names in OSM for the target districts were not measured.
- No published baseline exists for expected hallucination in this region, so effect sizes and sample needs are estimates until a pilot of about 30 places.

## Exactly what is already published, so that the gap claim is safe?

### Takeaway
Every ingredient is published separately. Only the specific combination appears open, and that rests on absence from about 20 varied searches. Claim it narrowly and re-run the check before submission.

### Cited Findings

| Element | Already done by | Not covered there |
|---|---|---|
| Geospatial hallucination taxonomy and OSM-based benchmark | [GeoHaluBench](https://arxiv.org/html/2507.19586v1) | Language, place size, small places |
| Venue hallucination vs verified records | [2607.06260](https://arxiv.org/html/2607.06260v1) | Outside US, non-English, small places |
| Non-existent entity refusal, including Place prompt | [PhantomBench](https://arxiv.org/html/2606.11105), [HalluLens](https://arxiv.org/html/2504.17550) | Real geography, non-English |
| Global North/South disparity | [Geo20Q+](https://arxiv.org/html/2508.05525v1) | Urdu, Roman Urdu, map ground truth |
| Local-level US benchmark | [LocalBench](https://arxiv.org/abs/2511.10459) | Non-US |
| Prompt language effect on geography | [GeoFact-X](https://arxiv.org/html/2507.05418v1), [KnowRecall](https://arxiv.org/pdf/2505.15075) | Urdu not confirmed, no small places |
| Urdu factuality and verification | [UrduFactCheck](https://arxiv.org/abs/2505.15063) | Place focus unconfirmed, Roman Urdu not seen |
| Roman Urdu vs Urdu performance | [U-MIRAGE](https://aclanthology.org/2026.abjadnlp-1.55.pdf) | Medical only |
| Travel plan failures | [TripTailor](https://arxiv.org/pdf/2508.01432), [MDPI audit](https://www.mdpi.com/2673-2688/6/9/236) | Pakistan, script variation |

### Inferences
- **Safe wording:** "To our knowledge, no prior study measures LLM hallucination about small places in northern Pakistan, or compares English, Urdu-script and Roman-Urdu prompts for place knowledge against gazetteer ground truth."
- **Unsafe wording:** "first study of geographic hallucination in low-resource languages", "first to detect fabricated places", or "LLMs are worse in Urdu" before data exists.
- Queries tried covered: geographic bias Global South; POI fabrication long-tail; prompt-language place hallucination; Urdu and Roman-Urdu factuality; romanized vs native script; Pakistan and Gilgit/Swat audit; South Asia travel audit; OSM claim verification; NLI POI verifier; non-existent place benchmarks; Urdu toponym consistency; rural vs urban hallucination.

### Gaps
- Direct Google Scholar, Semantic Scholar and proceedings-site searches were not run; the search tool was general web search, US-based. Before submission, do manual searches on Semantic Scholar and ACL Anthology using "Urdu" + "toponym/geographic/place", and read UrduFactQA, KnowRecall, Pak3H and SWORD.
- Papers from Sept 2026 onward appear fast in this area, so the gap could close before June 2027. Set a re-check for each term.
