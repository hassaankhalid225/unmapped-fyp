# Literature Review (working draft)

## 1. Itinerary planning as optimisation
- **Tourist Trip Design Problem / (Team) Orienteering Problem with Time Windows.** Choose a subset of POIs and order them to maximise collected score within time windows. It is NP-hard. Iterated Local Search heuristics (Vansteenwegen et al., 2009) give near-optimal results in milliseconds for realistic sizes. *Our use:* multi-day TOPTW with day-chained start points (`Documentation/07`).

## 2. LLM-based travel planning
- **TravelPlanner** (Xie et al., ICML 2024). A benchmark of multi-constraint travel planning. GPT-4-Turbo agents reach a **0.6 %** final pass rate. LLMs alone fail at constraint satisfaction.
- **LLM + formal solver** (Hao, Chen, Zhang & Fan, NAACL 2025). Translating requests to an SMT problem (Z3) lifts the pass rate to **93.9 %**, against about 10 % for o1-preview alone. *Implication:* use the LLM for language and the solver for planning (our ADR-0004).
- **ITINERA** (EMNLP 2024 Industry; KDD UrbComp 2024 best paper). Combines an LLM with cluster-aware spatial optimisation (hierarchical TSP) for urban citywalks. It shows that pure-LLM routes are circuitous.
- **TripCraft** (ACL 2025). A spatio-temporally fine-grained benchmark (1,000 queries; transit schedules, events, personas). LLMs still make temporal errors.
- **UTP-Bench** (2026). Critiques deterministic assumptions and adds uncertainty (delays, crowds). This motivates our hazard-aware re-routing.
- **Gap:** all of these use urban, data-rich settings (US, China, India cities). None covers mountainous, data-sparse regions.

## 3. POI discovery from social media
- Geotagged photo mining (Flickr/Twitter): clustering (DBSCAN/HDBSCAN) plus text mining to discover attractions and to recommend for cold-start and long-tail POIs (e.g. model-based recommendation from geotagged data, ResearchGate 2018; obscure-POI discovery work, arXiv 2110.06523; MDPI IJGI 2017).
- **Gap:** almost entirely English or Chinese, and photo-geotag-dependent. Little work extracts *unnamed or informal* places from text ("upar wala point").

## 4. Urdu / Roman-Urdu NLP
- Urdu NER datasets: UNER, MK-PUCIT, ZUNERA (~1.19 M tokens). Urdu-NERD (BiGRU). RomU-NER for Roman Urdu (PeerJ CS / PLOS ONE work on Urdu NER).
- Multilingual encoders (mBERT, XLM-R, MuRIL) handle the Arabic script. Roman-Urdu spelling variation is a known problem (no standard orthography).
- **Gap:** no tourism- or location-focused Roman-Urdu social-media dataset was found.

## 5. Travel-time estimation
- Routing engines (OSRM) assume road speeds from OSM tags. On mountain roads, slope, surface, season and vehicle make real times differ a lot. Learning residuals from GPS traces is standard in ETA research, but has not been applied to Pakistani mountain tourism roads.

## 6. Safety & credibility
- Hazard information in Pakistan is spread across NDMA, PMD, NHMP and NHA channels with no public APIs. The Murree 2022 inquiry cites failures in sharing warnings.
- Misinformation and promotional content in travel posts motivate credibility scoring (independent authors, geotag agreement, promotional-language detection).

## To read next (assign in S2)
- Vansteenwegen, Souffriau, Vanden Berghe & Van Oudheusden (2009), "Iterated local search for the team orienteering problem with time windows".
- Gavalas et al., survey on tourist trip design algorithms.
- XLM-R (Conneau et al., 2020); MuRIL (Khanuja et al., 2021).
- HDBSCAN (Campello et al., 2013; McInnes et al., 2017).
