# Model card — <M1 Spot-mention NER | M2 | M3 | M4 | M5>

| Field | Value |
|---|---|
| Version | |
| Owner | |
| Trained on | dataset version, date range, size |
| Base model | |
| Intended use | Candidate discovery for **human-verified** publishing only |
| Out of scope | Publishing coordinates without verification; profiling people |

## Metrics (test set)
| Metric | Overall | Urdu | Roman-Urdu | English |
|---|---|---|---|---|

## Baselines
Rule extractor · TF-IDF+LR · GPT/Gemini zero-shot (same test set).

## Known limitations
- Transliteration: "زیرو پوائنٹ" and "Zero Point" are not linked yet (cross-script entity linking = future work).
- Regional coverage limited to Swat and Galiyat.

## Ethical considerations
Author handles hashed (HMAC). No images stored. See Research/07-Ethics-Data-Collection.md.
