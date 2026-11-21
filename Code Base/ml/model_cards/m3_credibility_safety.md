# Model card — M3 Credibility + M3b Safety tier

| Field | Value |
|---|---|
| Version | see `artifacts/registry.json` (written at training time) |
| Owner | Unmapped FYP team |
| Architecture | LightGBM. M3: binary, monotone constraints (more independent authors / mentions / check-ins / sources never lower credibility; more geotag spread and promotional language never raise it), isotonic calibration on out-of-fold predictions, native TreeSHAP contributions for moderators. M3b: multiclass A/B/C. |
| Input | Aggregated evidence per candidate (`credibility/features.py` FEATURES); safety: `credibility/safety.py` SAFETY_FEATURES |
| Output | credibility ∈ [0,1] (calibrated) + per-feature contributions; safety tier A/B/C |
| Training data | D3 candidates labelled by field / guide / admin verification (`is_real`, `safety_tier`). Grouped CV by region. |
| Intended use | Candidate discovery and trip planning. Anything shown to travellers is **human-verified** (AGENTS.md §2.1, §2.5). |
| Out of scope | Publishing coordinates without verification; profiling people; regions outside Swat / Galiyat without re-evaluation. |
| Serving | `unmapped-ml discover` (batch). Fallback: transparent rule score `rule_v1`. |

## Metrics (test set — fill from `artifacts/tabular/m3_*.meta.json`)
Reported: M3: ROC-AUC + CI, PR-AUC, ECE (raw / calibrated), precision@k. M3b: macro-F1, quadratic weighted kappa, count of C predicted as A.

| Metric | Overall | Urdu | Roman-Urdu | English | Mixed |
|---|---|---|---|---|---|
| | | | | | |

> Numbers from `--synthetic` runs (registry flag `synthetic: true`) are pipeline smoke tests and must never be reported.

## Known limitations
- Small, regionally narrow training data (Swat, Galiyat); expect lower scores on unseen regions (report the region-held-out split).
- Social-media text drifts (new slang, spellings); re-train when the weekly error review shows new patterns.

## Ethical considerations
Author handles are HMAC-hashed and only used to count distinct authors and to group splits. No images are stored. See `Research/07-Ethics-Data-Collection.md`.
