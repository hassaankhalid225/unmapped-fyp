# Model card — M4 Travel-time correction

| Field | Value |
|---|---|
| Version | see `artifacts/registry.json` (written at training time) |
| Owner | Unmapped FYP team |
| Architecture | LightGBM (Huber loss) on target log(actual_s / osrm_s) per origin→destination leg; prediction clipped to ×0.8…×4.0 of OSRM. |
| Input | `travel_time/features.py` FEATURES: OSRM s/m/km·h⁻¹, vehicle, month, hour, weekend, peak season, start/end elevation, elevation gain, midpoint |
| Output | Corrected seconds for the optimizer's duration matrix |
| Training data | Consented app GPS traces + public GPX → legs via stop detection (`travel_time/traces.py`). CV grouped by trip. |
| Intended use | Candidate discovery and trip planning. Anything shown to travellers is **human-verified** (AGENTS.md §2.1, §2.5). |
| Out of scope | Publishing coordinates without verification; profiling people; regions outside Swat / Galiyat without re-evaluation. |
| Serving | Online in the API (`app/ml/adapters.py`, `/admin/ml/models`). Fallback: OSRM × vehicle factor. |

## Metrics (test set — fill from `artifacts/tabular/m4_travel_time.meta.json`)
Reported: MAPE / MAE of OSRM alone vs OSRM × model (+CI). Target: MAPE ↓ ≥ 30 %.

| Metric | Overall | Urdu | Roman-Urdu | English | Mixed |
|---|---|---|---|---|---|
| | | | | | |

> Numbers from `--synthetic` runs (registry flag `synthetic: true`) are pipeline smoke tests and must never be reported.

## Known limitations
- Small, regionally narrow training data (Swat, Galiyat); expect lower scores on unseen regions (report the region-held-out split).
- Social-media text drifts (new slang, spellings); re-train when the weekly error review shows new patterns.

## Ethical considerations
Author handles are HMAC-hashed and only used to count distinct authors and to group splits. No images are stored. See `Research/07-Ethics-Data-Collection.md`.
