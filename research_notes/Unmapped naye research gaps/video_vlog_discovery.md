# Place discovery and geolocation from travel videos and spoken vlogs: research gap assessment for Unmapped

Evidence labels used throughout:
- **[Read]**: page text was fetched and queried through a summarising tool. Re-check figures against the PDF before citing them in a thesis.
- **[Abstract]**: only the abstract or abstract-level page was read.
- **[Snippet]**: search-result text only; the paper itself was not opened or could not be parsed.
- **[Absence]**: the claim rests only on not finding something.

Search coverage: 13 web searches and 7 page fetches, on a general web index. ACL Anthology, Interspeech, ACM MM and SIGSPATIAL proceedings were NOT searched systematically. Two PDFs (CEUR Vol-3886 paper 3 and CHiPSAL 2025.20) could not be parsed. Every "unstudied" statement below is therefore provisional.

## What 2024-2026 work extracts POIs or geolocates from video, vlogs, or short-form content, and for which languages and regions?

### Takeaway
The core idea of reconstructing a visited-place sequence from a YouTube travel vlog is already published (VIR-Bench, Japan, English and Japanese). "Vlog to itinerary" is not a safe gap by itself. What remains open is the setting: low-resource code-mixed speech, data-sparse mountains, and places missing from maps.

### Cited Findings
- **VIR-Bench** is the closest prior work. It has 200 YouTube travel videos filmed in Japan (100 English-narrated, 100 Japanese-narrated), 3,689 POIs and 43 of 47 prefectures; annotators recorded each POI with timestamps and a Google Maps URL, and could mark a place UNKNOWN with a category — [VIR-Bench, Read](https://arxiv.org/html/2509.19002v2)
- VIR-Bench best scores: POI node F1 53.6 (GPT-4.1) and 52.8 (Gemini-2.5-Pro); transition edge F1 66.8 (Gemini-2.5-Pro). The authors identify transition edges as the bottleneck, and open-weight models lag proprietary ones — [VIR-Bench, Read](https://arxiv.org/html/2509.19002v2)
- In VIR-Bench, removing audio from Gemini-2.5-Flash cut transition edge F1 from 41.7 to 22.3. This is direct evidence that audio carries journey-order information — [VIR-Bench, Read](https://arxiv.org/html/2509.19002v2)
- VIR-Bench covers only Japan and lists geographic and linguistic diversity as future work, so an extension to other regions is an obvious next step that others may also take — [VIR-Bench, Read](https://arxiv.org/html/2509.19002v2)
- A CEUR workshop paper feeds aligned scene transcripts to a vision-language model to extract entities, including POIs, from travel videos. Dataset, language and accuracy are unknown because the PDF could not be parsed — [CEUR Vol-3886 paper 3, Snippet](https://ceur-ws.org/Vol-3886/paper3.pdf)
- Consumer tools already claim this function: VlogMap claims to extract locations from YouTube vlogs and Instagram Reels, and it depends on captions or descriptions — [VlogMap store page, Snippet, vendor claim](https://chromewebstore.google.com/detail/gjojcncjnnbbpiegeaifacnbmknddohf). PlaceSnap makes a similar claim — [PlaceSnap store page, Snippet, vendor claim](https://chromewebstore.google.com/detail/aeihoeolfhofbomjpkfnmnjcaonbjdhd)
- A Google ADK sample skill pulls transcripts from long travel vlogs to extract activities — [ADK sample, Snippet](https://tessl.io/registry/skills/github/google/adk-samples/poi-discovery-briefing)
- Older multimedia work compared gazetteer use with visual and audio cues for geo-tagging video — [Berkeley EECS-2012-109, Snippet](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2012/EECS-2012-109.pdf)
- Mining new POIs from crowd annotations (spatial clusters of pushpins plus repeated names) is an older precedent for discovering unlisted places — [Microsoft Research, Snippet](https://microsoft.com/en-us/research/?p=333650)

### Inferences
- A wrapper that sends a vlog to an LLM and plots the places is already a product category. It would meet neither the novelty nor the self-built-model requirement.
- VIR-Bench gives a ready metric design (node F1, transition edge F1) and a baseline to compare against.
- Caption-dependent tools should weaken where captions are absent or poor, as is plausible for Pashto and Hindko vlogs. This has not been measured.

### Gaps
- No study was found extracting POIs from Urdu, Pashto or Hindko video [Absence].
- No TikTok or Douyin place-extraction paper surfaced in one targeted search [Absence]. Chinese-language literature was not searched and is the likeliest place for a missed match.

## How well do current speech models handle Urdu, code-mixed Urdu-English, and Pashto? Are there place-name ASR error studies or gazetteer-biased ASR for toponyms?

### Takeaway
Fine-tuned Whisper reaches roughly 21-25% WER on clean Pashto and about 22% on Urdu broadcast speech, and one self-reported figure puts Urdu-English code-switching at 35%. Place-name errors have been measured for English street names and general entity biasing exists, but no toponym-focused study in Urdu or Pashto was found.

### Cited Findings
- **Pashto:** Pashto is absent from Whisper's pre-training data, and off-the-shelf output exceeds 100% WER, in Arabic, Dari or Urdu script — [Rahman 2026, single-author preprint, Abstract](https://arxiv.org/abs/2604.06507)
- Pashto results: vanilla full fine-tuning of whisper-base gives 21.22% WER on Common Voice v20, beating LoRA (+33.36 pp), frozen encoder (+14.76 pp) and multistage Urdu-to-Pashto transfer (+44.56 pp) — [Rahman 2026, Abstract](https://arxiv.org/abs/2604.06507)
- On Common Voice Pashto v24 (113 hours), whisper-small reaches 24.89% and large-v3-turbo 23.37%. The author calls small the practical optimum; online augmentation is worth 7.25 pp; checkpoints are on Hugging Face — [Rahman 2026, Abstract](https://arxiv.org/abs/2604.06507)
- Main Pashto errors are word-final suffix confusion and retroflex substitutions involving Pashto-specific /ts/ — [Rahman 2026, Abstract](https://arxiv.org/abs/2604.06507)
- **Urdu:** with Whisper-small, Urdu broadcast WER fell from 33.14% with 1 hour of fine-tuning data to 22.28% with 15 hours. PDF body unreadable, so this is from search text only — [Sehar et al., CHiPSAL 2025, Snippet](https://aclanthology.org/2025.chipsal-1.20.pdf)
- **Code-mixed:** a fine-tuned whisper-large-v3 card self-reports Urdu-English code-switch WER 0.354 on 1,000 clips and says conversational recognition dominates the error, not script choice. Not independently verified — [emads/whisper-large-v3-urdu-v2, Snippet](https://huggingface.co/emads/whisper-large-v3-urdu-v2)
- **Place names:** across 15 ASR models, 2,262 utterances, 78 speakers and 29 San Francisco streets, average transcription error was 44%. Whisper-Large had 14% overall WER but 27% street-name error — [Sorry, I Didn't Catch That, Read](https://arxiv.org/html/2602.12249v2)
- Accuracy was 46% for non-English-primary speakers versus 64% for English-primary speakers. Giving the full street list in the prompt raised average accuracy to 76% — [same, Read](https://arxiv.org/html/2602.12249v2)
- That paper fine-tuned whisper-base on under 1,000 synthetic XTTS utterances. Its reported improvement is inconsistent internally (about 60% in the abstract, 116% in section 6), so quote it with care — [same, Read](https://arxiv.org/html/2602.12249v2)
- **Biasing:** CB-Whisper runs open-vocabulary keyword spotting on Whisper encoder states and passes detected entities to the decoder as prompts. It reports better mixed error rate and entity recall, including on code-switching. Fine-tuning Whisper caused a slight error increase from catastrophic forgetting on internal test sets, so the authors kept the spotter separate — [CB-Whisper, Snippet](https://arxiv.org/abs/2309.09552v1)
- Zero-shot trie-based biasing with synthetic pronunciations reports about 42-43% lower biased-word WER on LibriSpeech — [Zero-shot Context Biasing listing, Snippet](https://arxiv.deeppaper.ai/papers/2508.17796v1/similar)
- Urdu NER resources exist (ZUNERA, about 1.19M tokens and 23 entity types) but no Urdu geoparsing or toponym-resolution dataset surfaced — [ZUNERA listing, Snippet](https://artboulevard.org/items/6580553/)
- Geoparsing is standardly split into toponym extraction and resolution to coordinates — [Gritta et al. guide, Snippet](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7406539/)

### Inferences
- These WERs come from clean or broadcast audio. Vlog audio has wind, road noise and music, so real figures should be worse.
- Overall WER can hide toponym failure, as the street-name study shows. Toponym recall is the right metric, and Urdu/Pashto toponym recall appears unmeasured.
- Local toponyms (Hindko or Pashto names inside Urdu sentences) are a harder case than the English street-name setting.
- The CB-Whisper forgetting finding argues for evaluating a separate gazetteer spotter against direct fine-tuning.

### Gaps
- No Hindko ASR model or dataset was searched in depth, and none surfaced. Treat Hindko as unsupported until shown otherwise.
- No toponym-specific ASR error study for Urdu, Pashto or any South Asian language was found [Absence, two query wordings].
- Whether XTTS supports Urdu or Pashto was not checked. From memory it supports Hindi but not these two; verify before planning synthetic data.

## How well do image geolocation models perform in northern Pakistan or mountainous data-sparse regions? Is there fine-grained landscape geolocation at valley level?

### Takeaway
No per-region evaluation for northern Pakistan was found. Global models are built and scored mostly on street-level or Flickr-style data, and the only mountain-specific line (skyline to DEM matching) is older, needs clean skylines and has given weak results at scale.

### Cited Findings
- PIGEON places 40.4% of predictions within 25 km on street-level images; PIGEOTTO trains on over 4 million Flickr and Wikipedia photos — [PIGEON, Snippet](https://arxiv.org/abs/2307.05845v2)
- VidTAG on Mapillary MSLS: 41.0% within 1 km versus 22.5% for fine-tuned GeoCLIP, median error 1.35 km versus 2.97 km. Its data is street-level, and the text read gave no per-region results — [VidTAG, Read](https://arxiv.org/html/2604.12159v1)
- Geolocation models are trained mostly on data from developed Western countries — [SenseCity Africa review, Snippet](https://www.themoonlight.io/en/review/regional-biases-in-image-geolocation-estimation-a-case-study-with-the-sensecity-africa-dataset). Vision-language models show bias toward well-known cities — [EMNLP 2025, Snippet](https://aclanthology.org/anthology-files/pdf/emnlp/2025.emnlp-main.910.pdf)
- Skyline-to-DEM matching localised Alpine photos on about 200 queries in Switzerland — [Saurer/Baatz 2012, Snippet](https://link.springer.com/content/pdf/10.1007/978-3-642-33709-3_37.pdf). The journal version uses over 1,000 queries — [IJCV 2016, Snippet](https://springerlink.bibliotecabuap.elogim.com/content/pdf/10.1007/s11263-015-0830-0.pdf)
- A skyline hashing thesis reports at most 17% localisation success for any field-of-view bin, attributed to coarse DEM resolution — [Stanford thesis, Snippet](https://purl.stanford.edu/cz696hm0983)
- Small camera roll changes can significantly alter skyline features, and weather or occlusion hides skylines — [Chen et al., Snippet](https://c4i.gmu.edu/~pcosta/F15/data/fileserver/file/472116/filename/Paper_1570111401.pdf)
- A mountainous day and night query dataset covers about 700 km² for DEM skyline matching; its date is not confirmed — [IEEE DataPort, Snippet](https://ieee-dataport.org/documents/multi-period-mountainous-visual-geolocation-dataset-daytime-and-nighttime-scalable)

### Inferences
- Vision alone is unlikely to separate neighbouring forested valleys. It is better used as a weak regional prior than as the main localiser.
- Handheld vlog footage with tilt, people and vehicles is a poor fit for skyline matching; expect only a minority of usable frames.
- A small students' experiment measuring GeoCLIP and StreetCLIP error on Swat and Galiyat frames would itself be new evidence, if no such evaluation exists.

### Gaps
- No GeoCLIP, StreetCLIP or PIGEON error figures for Pakistan, the Himalaya or the Karakoram were found [Absence, two queries]. The papers' full regional appendices were not read.
- No valley-level landscape classification or retrieval benchmark was found [Absence].
- No geotagged image dataset for Swat or Galiyat was found. Mapillary, Flickr and Wikimedia density there was not measured and should be checked first.

## Could speech, scenes, and video order together locate unmapped places? Has trajectory-from-vlog inference been done?

### Takeaway
Pieces exist separately: itinerary graphs from vlogs, visual GPS trajectories from video, and audiovisual geolocation with environmental sound. No work was found that uses spoken place names plus travel order to place an unnamed location along a route.

### Cited Findings
- VIR-Bench predicts ordered transition graphs from vlogs, but nodes are named places resolved via Google Places, and UNKNOWN places get no coordinates — [VIR-Bench, Read](https://arxiv.org/html/2509.19002v2)
- VidTAG predicts frame-wise GPS sequences with temporal alignment and refinement, evaluated with Discrete Fréchet Distance. It uses video frames, and the text read mentions no audio, speech or OCR — [VidTAG, Read](https://arxiv.org/html/2604.12159v1)
- Independent per-frame geolocation can produce erratic paths with jumps across continents — [VidTAG, Snippet](https://arxiv.org/pdf/2604.12159)
- Classical work localises video segments and fuses them with Bayesian tracking and a minimum-spanning-tree cleanup — [UCF City Scale Trajectory, Snippet](https://www.crcv.ucf.edu/research/city-scale-geo-spatial-trajectory-estimation-of-a-moving-camera/)
- GAReT (2024) enforces sequence consistency for cross-view video geolocation but depends on camera intrinsics and odometry — [GAReT, Snippet](https://ar5iv.labs.arxiv.org/html/2408.02840)
- The AVG benchmark (20,000 clips, 1,000 locations) fuses "acoustic atoms" with visual features, and it reports beating unimodal baselines. Summaries mention no OCR or transcripts — [Su and Liu 2026, Abstract](https://arxiv.org/abs/2603.05708)
- IARPA's draft LocUS programme seeks multimodal geolocation beyond imagery and lists human-speech-only data as out of scope. This signals funded competition in multimodal geolocation generally — [LocUS draft, Snippet](https://www.iarpa.gov/images/pdfs/LocUS/LocUS_DRAFT_program_overview_20251124.pdf)

### Inferences
- A mountain vlog follows a narrow road network, which is a strong constraint. A place name heard between two known waypoints can be limited to a short road segment, even if the place is not on any map.
- Speech-as-likelihood inside a route decoder is the most defensible combination found. It can be small and interpretable: an HMM or Viterbi decoder over an OpenStreetMap road graph.
- Vlogs are edited and can skip, reverse or recap. A strict order assumption will break and must be tested.

### Gaps
- No speech-transcript-aided video geolocation paper was found in a direct query [Absence, one direct query plus adjacent ones]. Check the citing papers of VIR-Bench and VidTAG before claiming this.
- How often vlogs follow true travel order has no published estimate that I found.

## What can students train on limited compute, and what legal and ethical constraints apply to YouTube/TikTok data?

### Takeaway
Fine-tuning whisper-small and training a small sequence or fusion model are realistic. The main constraint is legal: YouTube's terms bar downloading and scraping without permission, so the data plan needs a permission route before any collection.

### Cited Findings
- Whisper-small is reported as the practical size optimum at 113 hours of Pashto data — [Rahman 2026, Abstract](https://arxiv.org/abs/2604.06507). Few-hour fine-tuning already gives gains for Urdu — [CHiPSAL 2025, Snippet](https://aclanthology.org/2025.chipsal-1.20.pdf)
- Whisper-base fine-tuned with batch size 16 and fewer than 1,000 synthetic utterances improved street-name recognition, with gains concentrated on the speakers transcribed worst — [Sorry, I Didn't Catch That, Read](https://arxiv.org/html/2602.12249v2)
- Whisper-Large is about 7x slower and uses about 10x the virtual memory of Base — [same, Read](https://arxiv.org/html/2602.12249v2)
- YouTube's terms prohibit accessing, reproducing or downloading content unless the service expressly allows it or YouTube and relevant rights holders give prior written permission. They prohibit automated access, including scrapers, except public search engines following robots.txt or with YouTube's prior written permission — [YouTube Terms, Urdu-language version, Read](https://www.youtube.com/static?template=terms)
- YouTube reiterated to press that scraping is a "clear violation" of its terms — [Engadget, Snippet](https://engadget.com/ai/nvidias-ai-team-reportedly-scraped-youtube-netflix-videos-without-permission-204942022.html)
- Academic-only dataset licences still bind reuse — [CryptoSlate, Snippet, secondary source](https://cryptoslate.com/ai-training-dataset-used-by-tech-giants-allegedly-created-by-scraping-youtube-videos-in-violation-of-terms/)
- Fetched transcripts can carry prompt injection into an LLM agent, so they should be treated as untrusted input — [ADK skill security review, Snippet](https://tessl.io/registry/skills/github/google/adk-samples/poi-discovery-briefing/security)

### Inferences
- Creator permission alone does not clearly satisfy YouTube's terms, because the clause names YouTube as well as rights holders. The team should ask its supervisor or university legal office in writing.
- The safest data plan is videos that creators give directly as original files, plus the team's own field recordings from Swat and Galiyat. Team-recorded trips would also provide true GPS ground truth, which public vlogs lack.
- Publishing timestamps, annotations and derived labels instead of redistributing video reduces, but does not remove, the risk.
- Ethics beyond copyright: exposing fragile or private locations, identifiable people in footage, and safety of recommending unverified places in avalanche or landslide terrain. A human verification step before any place appears in the product is advisable. The project rule that LLMs never produce coordinates also fits a design where coordinates come only from gazetteers, road graphs and the team's own model.

### Gaps
- Pakistani copyright law, PECA and any text-and-data-mining exception were not resolved; the one search returned nothing useful. This needs local legal advice.
- TikTok's terms were not retrieved.
- Training times and GPU needs were not reported in the text read. Colab or Kaggle feasibility is an expectation, not a measured result.

## Exactly what is already published, so that the gap claim is safe?

### Takeaway
Do not claim the first vlog itinerary work, the first multimodal video geolocation, or the first entity-biased Whisper. A narrower claim is defensible only after a further check: toponym-focused recognition in code-mixed Urdu/Pashto vlogs, linked to a route, for places absent from map databases.

### Cited Findings
| Possible claim | Closest prior work | Safe? |
|---|---|---|
| Reconstructing itineraries from travel vlogs | [VIR-Bench](https://arxiv.org/html/2509.19002v2) | No |
| Frame-level GPS trajectories from video | [VidTAG](https://arxiv.org/html/2604.12159v1), [GAReT](https://ar5iv.labs.arxiv.org/html/2408.02840) | No |
| Sound plus vision geolocation | [AVG benchmark](https://arxiv.org/abs/2603.05708) | No |
| Biasing Whisper to named entities | [CB-Whisper](https://arxiv.org/abs/2309.09552v1) | No |
| Measuring ASR failure on place names | [Street-name study](https://arxiv.org/html/2602.12249v2) | Only if restricted to Urdu/Pashto |
| Fine-tuned Whisper for Pashto or Urdu | [Rahman 2026](https://arxiv.org/abs/2604.06507), [CHiPSAL 2025](https://aclanthology.org/2025.chipsal-1.20.pdf) | No, unless toponym-specific |
| Consumer map-from-vlog function | [VlogMap](https://chromewebstore.google.com/detail/gjojcncjnnbbpiegeaifacnbmknddohf) | No |
| Vlog POI extraction in Urdu, Pashto or Hindko | None found | Provisional [Absence] |
| Spoken toponyms plus travel order to locate places | None found | Provisional [Absence] |
| Locating places absent from map databases using a vlog route | None found; older crowd-annotation [precedent](https://microsoft.com/en-us/research/?p=333650) | Provisional [Absence] |

### Inferences
- The gap is an intersection of known components, so reviewers may call it incremental unless the study shows a measured effect, such as how much route order improves toponym resolution.
- Recommended wording: "To our knowledge, no prior work evaluates..." tied to specific languages and task.

### Gaps
- Before claiming the gap, check: forward citations of VIR-Bench, VidTAG and CB-Whisper; Google Scholar; ACL Anthology, Interspeech and SIGSPATIAL searches; Chinese-language work on Douyin; and Hindi or Indic vlog studies, which would be the nearest regional competitor.

## Which candidate studies are worth pursuing?

### Takeaway
Best option: combine Idea 1 (toponym-aware ASR) and Idea 2 (route decoder), with Idea 3 as the dataset that supports both. Idea 4 is a low-cost side experiment. Idea 5 is the most exciting and the riskiest, so treat it as a stretch goal.

### Cited Findings
**Idea 1: Toponym-aware speech recognition for mountain vlogs**
- Plain idea: teach a speech model to catch local place names that Whisper mishears, using a list of Swat and Galiyat names.
- Why interesting: overall WER can hide place-name failure — [street-name study](https://arxiv.org/html/2602.12249v2).
- Evidence unstudied: the nearest work is [English streets](https://arxiv.org/html/2602.12249v2), general [entity biasing](https://arxiv.org/abs/2309.09552v1) and [Pashto Whisper](https://arxiv.org/abs/2604.06507) without toponym analysis. No Urdu/Pashto toponym study found [Absence].
- Feasibility: high. Whisper-small or base, a few hundred annotated clips.
- Model to train: fine-tuned Whisper versus frozen Whisper plus a self-trained gazetteer keyword spotter, in the [CB-Whisper](https://arxiv.org/abs/2309.09552v1) style.
- Evaluation: toponym recall and precision, phonetic match, WER as a secondary metric, compared with vanilla Whisper and prompt-list baselines, split by unseen place names.
- Risk: medium. Pashto and Hindko data are scarce, spelling variation complicates scoring, and the novelty may seem narrow on its own.

**Idea 2: Journey decoder (speech plus travel order)**
- Plain idea: when a vlogger names several possible places, use the order of travel on the road network to choose the right ones.
- Why interesting: transition edges are the weak point in [VIR-Bench](https://arxiv.org/html/2509.19002v2), and audio helps there.
- Evidence unstudied: [VidTAG](https://arxiv.org/html/2604.12159v1) is vision only; VIR-Bench tests general LLMs and does not use road-network decoding. Speech-plus-route work not found [Absence].
- Feasibility: high. Runs on a CPU or small GPU using OpenStreetMap.
- Model to train: a small emission scorer (candidate toponym, ASR confidence, OCR and scene features) with HMM or CRF sequence decoding.
- Evaluation: toponym resolution accuracy, transition edge F1 as in VIR-Bench, Fréchet distance where GPS exists; ablations removing order, speech and vision.
- Risk: medium. Edited vlogs break order, and gazetteer gaps limit candidates.

**Idea 3: Pakistan Mountain Vlog dataset**
- Plain idea: a small, carefully labelled set of vlogs with spoken names, visit order and locations.
- Why interesting: VIR-Bench [names language and geographic diversity as future work](https://arxiv.org/html/2509.19002v2).
- Evidence unstudied: no equivalent found [Absence]. Others could publish first.
- Feasibility: medium. 40-80 videos is a realistic target (team estimate, not sourced). Annotation time is the cost.
- Model to train: none alone; it supports Ideas 1 and 2.
- Evaluation: inter-annotator agreement, LLM and open-weight baselines.
- Risk: high on legal grounds under [YouTube's terms](https://www.youtube.com/static?template=terms); mitigated by creator-supplied and team-filmed videos.

**Idea 4: How lost are geolocation models in Swat and Galiyat?**
- Plain idea: test GeoCLIP, StreetCLIP and similar models on geotagged local frames, then fine-tune a small regional head.
- Why interesting: [regional bias](https://aclanthology.org/anthology-files/pdf/emnlp/2025.emnlp-main.910.pdf) is known, but Pakistan's mountains are unmeasured in what I found.
- Evidence unstudied: [Absence] only, and full appendices of the main papers were not read.
- Feasibility: high if team-collected GPS photos are used.
- Model to train: a linear or small MLP head on frozen CLIP or GeoCLIP embeddings, over valley or road-segment classes.
- Evaluation: valley accuracy, median km error, leave-one-valley-out testing.
- Risk: medium. Likely a small contribution alone, and accuracy may be low. That result would still be reportable.

**Idea 5: Place the unmapped spot**
- Plain idea: find a spot a vlogger visits but that is not on maps, and estimate where it is from named waypoints on either side, travel time and scenes.
- Why interesting: it is Unmapped's product promise and goes past VIR-Bench, where [unknown places get only a category](https://arxiv.org/html/2509.19002v2).
- Evidence unstudied: none found [Absence]. The older [crowd annotation work](https://microsoft.com/en-us/research/?p=333650) used map pins instead of video.
- Feasibility: medium to low. Ground truth needs field visits or hidden-gazetteer tests.
- Model to train: road-segment interval predictor built on the Idea 2 decoder.
- Evaluation: remove known places from the gazetteer and measure distance along the road when recovering them; add a small field-verified set.
- Risk: high. Few vloggers may give enough cues, the hold-out test favours known places, and verified sites raise safety and overtourism concerns.

### Inferences
- A year-long plan to June 2027 could run: legal check and gap re-check first, then dataset and Idea 1, then Idea 2, then evaluating Idea 5 by hold-out.
- The self-built model requirement is best met by the fine-tuned ASR or keyword spotter and the sequence decoder.
- Publication fit is more likely at a regional or workshop venue (such as CHiPSAL-type workshops) than a main CVPR or ACM MM track. This is my judgment.

### Gaps
- All "evidence unstudied" entries are limited by the search coverage stated at the top.
- Actual availability of suitable Swat and Galiyat vlogs, the share in Pashto or Hindko, and how often places are named aloud were not measured. A pilot annotating 5-10 videos would settle this quickly.
