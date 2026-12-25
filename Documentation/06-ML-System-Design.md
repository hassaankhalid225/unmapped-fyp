# ML System Design — Unmapped

The university requires a **self-built ML model**, not an API wrapper. This document defines five trained models plus one optimizer. An LLM is used **only** for weak labelling and text parsing. It is never the source of coordinates or plans.

## 1. Overview

| ID | Model | Type | Input | Output | Baseline | Target |
|---|---|---|---|---|---|---|
| M1 | Spot-mention NER | Token classification (BIO) | post text (ur / roman-ur / en, code-mixed) | spans: `PLACE`, `ANCHOR` (known nearby place), `ROUTE_HINT` | BiLSTM-CRF; GPT zero-shot | entity F1 ≥ 0.75 |
| M2 | Hidden-spot classifier | Multi-task classification | mention + context + OSM/Google match features | `hidden / known / not_a_place`; `tourist_worthy` | TF-IDF + LR | macro-F1 ≥ 0.75 |
| M3 | Credibility & safety scorer | Gradient boosting (LightGBM) | aggregated evidence features | credibility ∈ [0,1], safety tier A/B/C | rule-based score | AUC ≥ 0.85 |
| M3b | Safety tier | Multiclass (LightGBM) | elevation, road distance, access, hazard/season keywords, alerts | tier A/B/C | rule tiers | QWK ≥ 0.7, zero C→A on test |
| M4 | Travel-time correction | Regression (LightGBM) | origin→destination leg features + season + vehicle | log(actual / OSRM) | raw OSRM | MAPE ↓ 30 % vs OSRM |
| M5 | Visit-duration predictor | Regression | category, crowd, season, group size | minutes | category median | MAE ≤ 15 min |

## 2. Data

| Dataset | Source | Size target | Labels |
|---|---|---|---|
| D1 Posts | public logged-out Instagram/Facebook captions + comments, YouTube vlog titles/descriptions/transcripts, travel blogs (manually collected, see `Research/07-Ethics-Data-Collection.md`) | 5,000 posts | M1 spans, M2 classes |
| D2 Gazetteer | OSM Pakistan extract (Geofabrik) + GeoNames + manual anchors | ~50k names | for matching |
| D3 Candidates | output of M1/M2 → clustering | ~1,000 | M3 labels from field/guide/admin verification |
| D4 GPS traces | consented app traces + public GPX (Wikiloc, OSM traces) | 200 trips | M4 residuals |
| D5 Visits | check-in dwell time + survey | 1,000 visits | M5 |

Annotation is done in Label Studio (`Code Base/ml/annotation/label_studio_ner.xml`). Guidelines are in `Research/05-Dataset-Annotation-Guidelines.md`. Two annotators work on 20 % overlap, with a target Cohen's κ ≥ 0.7.

## 3. Pre-processing (`ml/src/unmapped_ml/text/normalize.py`)
1. Unicode NFKC. Strip URLs, @handles (hashed), emojis are kept as tokens (useful signal 📍🏔️).
2. **Roman-Urdu normalisation**: a spelling-variant map (`ml/resources/roman_urdu_variants.tsv`), e.g. *jheel / jhil / jeel → jheel*, *aabshar / abshar → aabshar*.
3. Script detection per token (Arabic script vs Latin).
4. Near-duplicate removal (MinHash, Jaccard ≥ 0.8).

## 4. Models

### M1 — NER
- Backbone: `xlm-roberta-base` (multilingual; covers Urdu script). Ablations: `bert-base-multilingual-cased`, `muril-base-cased`.
- Head: token classification + optional CRF.
- Training: lr 3e-5, batch 16, 8 epochs, early stopping on dev F1, max_len 256.
- Weak supervision: an LLM pre-annotates and humans correct it. Report results with and without the weak labels.
- Export: ONNX with int8 embeddings (`unmapped_ml/onnx_utils.py`) for CPU inference in the offline discovery batch.

### M2 — Hidden-spot classifier
- Input: `[mention] </s> [context window ±64 tokens]` + tabular features:
  - `osm_match_score` (trigram similarity to nearest OSM name within 5 km of the anchor)
  - `google_match` (boolean, cached, only when within quota)
  - `mention_count`, `distinct_authors`, `has_route_hint`, `anchor_distance_km`
- Architecture: XLM-R [CLS] embedding ⊕ tabular → MLP, two heads.

### Geocoder (deterministic + learned ranking)
1. Resolve `ANCHOR` mentions against the gazetteer.
2. Use geotags (when the post has a location tag) and the photo's EXIF from user submissions.
3. Parse route hints ("Malam Jabba se 20 min upar", "chairlift ke peeche") into distance/direction constraints.
4. Produce a candidate point and an uncertainty radius. Cluster across posts with HDBSCAN (haversine).
5. Output: `{lat, lng, uncertainty_m, confidence}`. **Never published without human verification.**

### M3 — Credibility & safety
Features: mention_count, distinct_authors, recency (days), source diversity, geotag agreement (std of geotags in m), promotional-language score, check-in count, photo-geo agreement, moderator notes, elevation, distance from road, access-difficulty keywords, seasonal keywords.
Model: LightGBM with monotonic constraints (more independent authors never lowers credibility). SHAP values are shown to moderators.

### M4 — Travel-time correction
Unit: an origin→destination **leg between two stops**. The optimizer's matrix needs legs, and every leg feature is known at planning time. Target: `log(actual_s / osrm_s)`, because mountain-road errors are multiplicative. The prediction is clipped to ×0.8–×4.0 of OSRM. Features are in `ml/src/unmapped_ml/travel_time/features.py`, which training and the API share:
- OSRM seconds, metres and speed
- vehicle, month, hour, weekend, peak season
- start/end elevation and elevation gain
- leg midpoint

Legs are built from GPS traces by stop detection (`travel_time/traces.py`). CV is grouped by trip. Segment-level road class, surface and curvature are future work.
The corrected matrix feeds the optimizer.

### M5 — Visit duration
Target: dwell minutes from check-in/out or survey. Features: category, access difficulty, group size, pace, month, weekday/weekend.

### M3b — Safety tier
LightGBM multiclass (A family-safe / B caution / C experienced only). Features are in `credibility/safety.py`:
- elevation, distance from road, access difficulty, slope
- hazard and seasonal keyword scores
- near river, hazard alerts within 5 km in the last 365 days
- credibility

It reports macro-F1, quadratic weighted kappa, and the count of C spots predicted as A (must be 0).

### Implementation notes (2026-11-22)
- **M1:** CRF over words, gathered at each word's first sub-word. BIO-invalid transitions are hard-masked, layer-wise LR decay, AMP, early stopping on dev F1, loss weights per `label_source` (gold 1.0, synthetic 0.5, weak 0.3). The ONNX export carries only the sub-word logits. Viterbi runs in NumPy at serving time.
- **Weak supervision:** labelling functions (gazetteer anchors/attractions, route-hint grammar in en/roman-ur/ur, head-noun place patterns) with priority-based conflict resolution (`ner/weak_labeler.py`).
- **Synthetic corpus** (`data/synthetic.py`): compositional hidden-spot names with an entity-disjoint holdout. It is for pipeline tests and warm-up only, never reported.
- **Tabular models** share `tabular/lgbm.py`: grouped K-fold OOF metrics, mean best iteration for the final fit, fixed categorical vocabularies, and `<name>.meta.json`.
- **Registry:** `artifacts/registry.json` records version, relative path, sha256, metrics and the synthetic flag.

## 5. Serving

```
Code Base/ml/  --train-->  artifacts/{m1_ner.onnx, m2.onnx, m3.txt, m4.txt, m5.txt, *.json}
                              │ (uploaded to object storage, registered in model_registry)
Code Base/services/api/app/ml/  loads active versions at startup (lazy) → typed adapters
```
- Batch inference runs in `pipelines/` (nightly) for M1–M3.
- Online inference in the API is limited to M4 and M5 (cheap, LightGBM) during itinerary generation.
- Each prediction stores `model_version`.
- The API resolves models through `ML_ARTIFACTS_DIR/registry.json` (compose mounts `./ml/artifacts` read-only). `GET /admin/ml/models` shows registered vs. served versions. Every adapter has a deterministic fallback, so no model is ever required to plan a trip.
- Training happens on Kaggle; the step-by-step guide is `Code Base/ml/kaggle/KAGGLE_GUIDE.md`.

## 6. Evaluation & reporting (paper)
- M1: entity-level P/R/F1 (seqeval), per language/script breakdown.
- M2: macro-F1, confusion matrix, ablation (text-only vs +tabular).
- Geocoder: median error (m), Acc@1km, Acc@5km against field-verified points.
- M3: AUC, precision@k of verified spots, calibration (ECE).
- End-to-end: % of shown hidden spots that are real and reachable (field check of a stratified sample).
- M1 baselines on the same test set: rules, BiLSTM-CRF (`ner/bilstm.py`) and a zero-shot / few-shot LLM (`ner/llm.py`, local model or API). The LLM only labels phrases copied from the post; phrases that are not in the post are dropped and counted.

## 7. Responsible AI
- No personal profiling. Author handles are hashed with a salt and used only to count distinct authors.
- Model cards live in `ml/model_cards/`.
- Bias check: performance per script (Urdu vs Roman vs English) and per region.
