# Model card — M1 Spot-mention NER

| Field | Value |
|---|---|
| Version | see `artifacts/registry.json` (written at training time) |
| Owner | Unmapped FYP team |
| Architecture | xlm-roberta-base encoder + linear emissions + BIO-constrained linear-chain CRF over words (first sub-word). Ablations: mBERT, MuRIL, XLM-R large, no-CRF. |
| Input | Post text (Urdu / Roman-Urdu / English, code-mixed) |
| Output | Spans PLACE / ANCHOR / ROUTE_HINT with char offsets |
| Training data | Gold (Label Studio, adjudicated) + weak labels (labelling functions, train only, loss weight 0.3) + synthetic (train only when gold exists, weight 0.5). Splits grouped by author, stratified by script, test frozen. |
| Intended use | Candidate discovery and trip planning. Anything shown to travellers is **human-verified** (AGENTS.md §2.1, §2.5). |
| Out of scope | Publishing coordinates without verification; profiling people; regions outside Swat / Galiyat without re-evaluation. |
| Serving | ONNX int8 (`onnx/model.int8.onnx`) + `tokenizers` + NumPy Viterbi — CPU, no PyTorch. Fallback: labelling functions (`rules_v2`). |

## Metrics (test set — fill from `artifacts/m1_ner/test_report.json`)
Reported: Entity P/R/F1 (seqeval strict IOB2) overall, per type, per script, per region, unseen entities; bootstrap 95 % CI; same-test rule baseline.

| Metric | Overall | Urdu | Roman-Urdu | English | Mixed |
|---|---|---|---|---|---|
| | | | | | |

> Numbers from `--synthetic` runs (registry flag `synthetic: true`) are pipeline smoke tests and must never be reported.

## Known limitations
- Small, regionally narrow training data (Swat, Galiyat); expect lower scores on unseen regions (report the region-held-out split).
- Social-media text drifts (new slang, spellings); re-train when the weekly error review shows new patterns.

## Ethical considerations
Author handles are HMAC-hashed and only used to count distinct authors and to group splits. No images are stored. See `Research/07-Ethics-Data-Collection.md`.
