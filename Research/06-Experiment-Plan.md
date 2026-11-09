# Experiment Plan

## Data splits
70/10/20 train/dev/test, stratified by script. The test set is frozen in Jan 2027 and never used for tuning. A separate **region-held-out** test (train Swat → test Galiyat) measures generalisation.

## Experiments
| ID | Question | Systems | Metric |
|---|---|---|---|
| E1 | How well can we find place mentions? | rule extractor · BiLSTM-CRF · mBERT · MuRIL · **XLM-R** · GPT/Gemini zero-shot & 5-shot | entity P/R/F1 (seqeval), per script |
| E2 | Does weak LLM pre-labelling help? | XLM-R gold-only vs gold + corrected weak labels | F1 vs annotation hours |
| E3 | Hidden vs known | TF-IDF+LR · XLM-R text-only · **XLM-R + tabular** | macro-F1, confusion matrix |
| E4 | Geolocation of informal places | gazetteer-only · + geotags · **+ anchor/route hints** | median error (m), Acc@1km, Acc@5km |
| E5 | Credibility ranking | rule score · LightGBM · LightGBM + check-ins | AUC, precision@10/20 of queue, ECE |
| E6 | End-to-end usefulness | pipeline top-k → field/guide verification | % real & reachable; % new (not on Google/OSM) |
| E7 (secondary) | Mountain ETA | OSRM · OSRM × factor · **M4 residual** | MAE, MAPE; itinerary feasibility violations |
| E8 (secondary) | Re-route quality | random · greedy · **stability-constrained OPTW** | plan stability (Jaccard), novelty, score, solve time |
| E9 | Usability | app pilot | SUS, task success, time-to-plan |

## Reporting
- Mean ± std over 3 seeds. Paired bootstrap for significance.
- Error analysis: 50 random errors per model, categorised (transliteration, spelling, implicit place, ...).
- All configs in `Code Base/ml/configs`. Metrics JSON is saved beside the artifacts.
