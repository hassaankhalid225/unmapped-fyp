# Unmapped ML

These are the self-trained models for hidden-spot discovery and realistic itineraries. The
design is in `Documentation/06-ML-System-Design.md`. To train on a GPU, follow
**[`kaggle/KAGGLE_GUIDE.md`](kaggle/KAGGLE_GUIDE.md)**.

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -e ".[dev]"        # rules, geocoder, LightGBM models, TF-IDF baseline
.venv\Scripts\python -m pip install -e ".[nlp]"        # + PyTorch/Transformers/ONNX for M1/M2 (GPU: Kaggle)
.venv\Scripts\python -m pytest -q                      # RUN_SLOW=1 also fine-tunes a tiny transformer on CPU
```

## Models

| ID | Model | Code | Train with | Served by |
|---|---|---|---|---|
| M1 | Spot-mention NER: XLM-R + BIO-constrained CRF | `ner/` | `unmapped-ml train-ner` (GPU) | `ner/infer.py`: ONNX int8 + NumPy Viterbi, falls back to rules |
| M2 | Hidden / known / not_a_place + tourist_worthy: XLM-R ⊕ tabular, multi-task | `classifier/` | `train-m2-baseline` (CPU), `train-m2` (GPU) | `classifier/infer.py`: ONNX, then TF-IDF, then heuristic |
| M3 | Credibility: LightGBM, monotone, isotonic-calibrated, with SHAP | `credibility/train.py` | `train-credibility` | `credibility/infer.py` (batch) |
| M3b | Safety tier A/B/C: LightGBM multiclass | `credibility/safety.py` | `train-safety` | batch |
| M4 | Travel-time correction, log(actual/OSRM) per leg | `travel_time/` | `train-travel-time` | API `app/ml/adapters.py` (online) |
| M5 | Visit duration, log1p(minutes) | `visit_duration/` | `train-visit-duration` | API planner (online) |

**Paper baselines for M1** (experiment E1; never served by the app, and not in the registry):

| Baseline | Command | Needs |
|---|---|---|
| Rules | runs inside `train-ner` | nothing |
| BiLSTM-CRF | `train-ner-bilstm` | CPU, about 5 minutes |
| Zero-shot / 5-shot LLM | `eval-ner-llm --shots 0` / `--shots 5` | local model on CPU or GPU, or `--backend api` with `LLM_API_KEY` |

Every command accepts `--help`. Tabular trainers also take `--synthetic N`, which runs a
smoke test that the registry flags and which must never be reported.

## Data workflow

```
pipelines/*.py ──► data/raw/posts.jsonl ──► unmapped-ml labelstudio preannotate ──► Label Studio
                                                                                       │ export
     unmapped-ml agreement (kappa ≥ 0.7) ◄── unmapped-ml labelstudio export ◄──────────┘
                                                   │ gold.jsonl
unmapped-ml build-datasets --gold … --raw-posts … --synthetic N
   └─► data/processed/{ner,m2}_{train,dev,test}.jsonl + split_manifest.json (frozen test) + dataset_stats.json
```

Each `label_source` may only go into certain splits:

| `label_source` | train | dev | test |
|---|---|---|---|
| gold | yes | yes | yes |
| weak | yes | no | no |
| synthetic | yes | only when there is no gold | only when there is no gold |

Splits are grouped by author, stratified by script, and the test split stays frozen.

## Artifacts and serving

Training writes to `artifacts/` (git-ignored, except the registry and the M4/M5 files that the API serves) and records every model in
`artifacts/registry.json`: version, relative path, sha256, metrics and the synthetic flag.
The API reads `ML_ARTIFACTS_DIR/registry.json` and serves M4/M5 online.
`GET /api/v1/admin/ml/models` shows what is registered and what the API is actually serving.
The discovery batch picks M1 to M3 from the registry:

```powershell
.venv\Scripts\unmapped-ml discover --posts data\raw\posts.jsonl --gazetteer data\gazetteer_seed.csv --out data\processed\candidates.jsonl
cd ..\services\api; python -m scripts.import_candidates ..\..\ml\data\processed\candidates.jsonl --region swat-malam-jabba
```

## Layout

```
configs/           hyper-parameters, one YAML per model (single source of truth)
kaggle/            01_m1_ner / 02_m2_classifier / 03_tabular notebooks + KAGGLE_GUIDE.md
scripts/           make_kaggle_bundle.py
model_cards/       one card per model
src/unmapped_ml/
  text/            normalize (NFKC, Roman-Urdu variants, dedupe, promo score), tokenize (char offsets)
  data/            synthetic corpus, Label Studio I/O, agreement, splits, build, script detection
  ner/             bio, weak_labeler (labelling functions), crf, model, data, train, evaluate, export, infer
  classifier/      features (M2 contract), baseline, model, train, infer, heuristic fallback
  credibility/     features, train (M3), safety (M3b), infer
  travel_time/     features (shared with API), traces (GPX → legs), train
  visit_duration/  features (shared with API), train
  tabular/lgbm.py  grouped-CV LightGBM trainer, fixed categorical vocabularies, meta JSON
  geocode/         gazetteer (aliases), route hints, resolver, cross-script linker, cluster
  hazard_replay/   road-status classifier + historical replay benchmark
  evaluation/      bootstrap CI, ECE, precision@k, MAPE
  registry.py      artifacts/registry.json
  pipeline.py      posts → candidates (M1 → M2 → geocode → cluster → M3)
```
