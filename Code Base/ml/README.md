# Unmapped ML

Self-trained models for hidden-spot discovery and realistic itineraries. Design: `Documentation/06-ML-System-Design.md`.

```bash
pip install -e ".[dev]"            # light deps: rules, geocoder, LightGBM (M3/M4)
pip install -e ".[nlp]"            # + PyTorch/Transformers for M1/M2 (use Kaggle/Colab GPU)
pytest

# discovery batch (rule extractor until M1 is trained)
unmapped-ml discover --posts data/samples/posts_sample.jsonl --gazetteer data/gazetteer_seed.csv --out data/processed/candidates.jsonl
# → import into the API DB:  cd ../services/api && python -m scripts.import_candidates ../../ml/data/processed/candidates.jsonl --region swat-malam-jabba

unmapped-ml train-ner              # M1 (configs/m1_ner.yaml)
unmapped-ml train-credibility      # M3 (configs/m3_credibility.yaml)
unmapped-ml train-travel-time      # M4
```

## Layout
```
configs/            hyper-parameters (single source of truth)
annotation/         Label Studio config
resources/          Roman-Urdu spelling variants, route-hint patterns
data/samples/       5 synthetic demo posts (real data is git-ignored)
src/unmapped_ml/
  text/normalize.py         NFKC, Roman-Urdu canonicalisation, dedupe, promo score
  ner/                      rule_extractor (baseline / weak labels) · train.py (XLM-R fine-tune)
  geocode/                  gazetteer (fuzzy) · route_hints · resolver · cluster
  credibility/              features (model contract) · rule baseline · LightGBM train
  travel_time/train.py      M4 residual model
  pipeline.py               posts → candidates.jsonl
model_cards/        one card per released model
artifacts/          exported models (git-ignored) → loaded by services/api/app/ml/adapters.py
```
