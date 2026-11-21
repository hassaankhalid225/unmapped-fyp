# Model card — M5 Visit-duration predictor

| Field | Value |
|---|---|
| Version | see `artifacts/registry.json` (written at training time) |
| Owner | Unmapped FYP team |
| Architecture | LightGBM (L1) on log1p(minutes), clipped to 10–360 min. |
| Input | `visit_duration/features.py` FEATURES: category, access difficulty, group size, pace, month, weekend, arrival hour, popularity, elevation, hidden |
| Output | Minutes per visit |
| Training data | Check-in dwell times + post-trip survey (D5). CV grouped by place. |
| Intended use | Candidate discovery and trip planning. Anything shown to travellers is **human-verified** (AGENTS.md §2.1, §2.5). |
| Out of scope | Publishing coordinates without verification; profiling people; regions outside Swat / Galiyat without re-evaluation. |
| Serving | Online in the API planner. Fallback: curated `visit_duration_min`, then category median. |

## Metrics (test set — fill from `artifacts/tabular/m5_visit_duration.meta.json`)
Reported: MAE (+CI) vs leave-place-out category median. Target MAE ≤ 15 min.

| Metric | Overall | Urdu | Roman-Urdu | English | Mixed |
|---|---|---|---|---|---|
| | | | | | |

> Numbers from `--synthetic` runs (registry flag `synthetic: true`) are pipeline smoke tests and must never be reported.

## Known limitations
- Small, regionally narrow training data (Swat, Galiyat); expect lower scores on unseen regions (report the region-held-out split).
- Social-media text drifts (new slang, spellings); re-train when the weekly error review shows new patterns.

## Ethical considerations
Author handles are HMAC-hashed and only used to count distinct authors and to group splits. No images are stored. See `Research/07-Ethics-Data-Collection.md`.
