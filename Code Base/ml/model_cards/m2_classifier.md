# Model card — M2 Hidden-spot classifier

| Field | Value |
|---|---|
| Version | see `artifacts/registry.json` (written at training time) |
| Owner | Unmapped FYP team |
| Architecture | Pair encoding `[mention] </s> [context ±64 tokens]` → XLM-R [CLS] ⊕ MLP(9 tabular features) → heads: 3-way class + tourist_worthy. Loss: weighted CE (label smoothing 0.05) + 0.5·BCE (places only). Baseline: TF-IDF char 2–5 + word 1–2 + scaled tabular → multinomial LR. |
| Input | Mention + context + tabular (`classifier/features.py` TABULAR: osm_match_score, google_match, log mention_count, log distinct_authors, has_route_hint, anchor_distance_km, promo_score, exclusivity_cues, commercial_cues) |
| Output | P(hidden / known / not_a_place), P(tourist_worthy) |
| Training data | Per-PLACE labels from the same annotated posts as M1 (Research/05 §2). |
| Intended use | Candidate discovery and trip planning. Anything shown to travellers is **human-verified** (AGENTS.md §2.1, §2.5). |
| Out of scope | Publishing coordinates without verification; profiling people; regions outside Swat / Galiyat without re-evaluation. |
| Serving | ONNX int8 → TF-IDF baseline (joblib) → lexical heuristic fallback. |

## Metrics (test set — fill from `artifacts/m2_classifier/test_report.json`, `baseline_report.json`)
Reported: Macro-F1 + 95 % CI, confusion matrix, per script, worthy AUC; ablation text-only vs +tabular.

| Metric | Overall | Urdu | Roman-Urdu | English | Mixed |
|---|---|---|---|---|---|
| | | | | | |

> Numbers from `--synthetic` runs (registry flag `synthetic: true`) are pipeline smoke tests and must never be reported.

## Known limitations
- Small, regionally narrow training data (Swat, Galiyat); expect lower scores on unseen regions (report the region-held-out split).
- Social-media text drifts (new slang, spellings); re-train when the weekly error review shows new patterns.

## Ethical considerations
Author handles are HMAC-hashed and only used to count distinct authors and to group splits. No images are stored. See `Research/07-Ethics-Data-Collection.md`.
