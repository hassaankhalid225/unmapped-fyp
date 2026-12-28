# Training Unmapped models on Kaggle — step by step

This guide takes you from "no trained models" to "the live API serves my models". It has
two tracks:

- **Track A (today):** train everything on the built-in synthetic data. This shows that the
  whole pipeline works end to end. **Never put these numbers in the paper.**
  Keep these models out of `artifacts/` on the server: the API serves any registered M4/M5,
  and only logs a warning when they are synthetic. Locally, set
  `UNMAPPED_ML_ARTIFACTS=<ml>/artifacts/smoke-synthetic` before training.
- **Track B (the research run):** the same steps with your real annotated data.

| Notebook | What it trains | Kaggle accelerator | Time (approx.) |
|---|---|---|---|
| `01_m1_ner.ipynb` | M1 spot-mention NER (XLM-R + CRF), rule baseline, ONNX int8 | GPU T4 x2 | 15–40 min |
| `02_m2_classifier.ipynb` | M2 hidden/known/not_a_place: TF-IDF baseline + XLM-R ⊕ tabular | GPU T4 x2 | 10–30 min |
| `03_tabular_m3_m4_m5.ipynb` | M3 credibility, M3b safety tier, M4 travel time, M5 visit duration | None (CPU) | 2–5 min |

---

## 0. One-time setup on your laptop

```powershell
cd "Code Base\ml"
python -m venv .venv
.venv\Scripts\python -m pip install -e ".[dev,nlp]"
.venv\Scripts\python -m pytest -q          # everything should pass (1 slow test skipped)
```

Create a Kaggle account and **verify your phone number**. Kaggle requires this before it
enables GPUs and internet in notebooks. You get about 30 GPU hours per week for free.

## 1. Build the datasets on your laptop

### Track A — synthetic only

```powershell
.venv\Scripts\unmapped-ml build-datasets --synthetic 6000
```

### Track A+ — open real text (no account or key needed)

Real text with weak labels for training. Dev and test stay synthetic until there is gold.
```powershell
# downloads: enwikivoyage-latest-pages-articles.xml.bz2 (dumps.wikimedia.org, 133 MB),
# wikimedia/wikipedia 20231101.ur parquet (Hugging Face, 168 MB), UCI Roman Urdu zip (1.6 MB)
pip install pyarrow
python ..\pipelines\open_corpus.py --wikivoyage <voyage.xml.bz2> --urwiki <ur.parquet> --uci "<Roman Urdu DataSet.csv>" --out data\raw\posts_open.jsonl
.venv\Scripts\unmapped-ml build-datasets --raw-posts data\raw\posts_open.jsonl --gazetteer data\gazetteer.csv --synthetic 6000
.venv\Scripts\unmapped-ml labelstudio preannotate --posts data\raw\posts_open.jsonl --gazetteer data\gazetteer.csv --out data\raw\ls_tasks.json
```

### Track B — real data

1. **Collect posts.** Follow the rules in `Research/07-Ethics-Data-Collection.md`: public,
   logged-out content only, author handles hashed.
   ```powershell
   $env:YOUTUBE_API_KEY="..."; $env:HASH_SALT="<long random secret>"
   python ..\pipelines\youtube_collect.py --query "Malam Jabba hidden places" --max 300
   python ..\pipelines\manual_import.py ...        # Instagram/Facebook rows you copied by hand
   ```
   Each row in `data/raw/posts*.jsonl` looks like this:
   `{"id","source","text","author_hash","date","geotag","lang_hint","region"}`.
2. **Pre-annotate** the posts so annotators correct labels instead of starting from scratch:
   ```powershell
   .venv\Scripts\unmapped-ml labelstudio preannotate --posts data\raw\posts.jsonl --gazetteer data\gazetteer.csv --out data\raw\ls_tasks.json
   ```
3. **Annotate in Label Studio.** `python scripts/make_annotation_kit.py --posts data\raw\posts.jsonl` makes
   the files for both annotators; follow `annotation/HOW_TO_LABEL.md`.
   - Install and start it: `pip install label-studio`, then `label-studio start`.
   - Create a project and paste `annotation/label_studio_ner.xml` as the labelling config.
   - Import `ls_tasks.json`.
   - Two annotators label the data and share 20 % of the posts, following `Research/05`.
4. **Check agreement.** Export from Label Studio as JSON, then run:
   ```powershell
   .venv\Scripts\unmapped-ml agreement --ls-json data\raw\ls_export.json      # target kappa >= 0.7
   .venv\Scripts\unmapped-ml labelstudio export --ls-json data\raw\ls_export.json --out data\processed\gold.jsonl
   ```
5. **Build the splits.** The test split is frozen in `data/processed/split_manifest.json`.
   Commit that file and never delete it.
   ```powershell
   .venv\Scripts\unmapped-ml build-datasets --gold data\processed\gold.jsonl --raw-posts data\raw\posts.jsonl --synthetic 3000
   ```
   With gold data present, dev and test are gold-only. Weak and synthetic rows go to train only.
6. **Tabular CSVs** (put them in `data/processed/`):
   - `candidates_labelled.csv` (M3): export `spot_candidates` from the admin panel or database.
     It needs the M3 feature columns from `ml_scores.features`, `is_real` (1 if approved and
     verified on the ground, 0 if rejected) and `region`.
   - `spots_safety.csv` (M3b): the `SAFETY_FEATURES` columns plus `safety_tier` (A/B/C, set by
     the field verifier) and `region`.
   - `legs.csv` (M4): `unmapped-ml gps-legs --gpx "data\raw\gpx\*.gpx" --vehicle car --osrm http://localhost:5000 --out data\processed\legs.csv`.
   - `visits.csv` (M5): check-in dwell times and the post-trip survey. Columns are
     `visit_duration/features.py` FEATURES plus `minutes` and `place_id`.

7. **Run the paper baselines** (experiment E1) once the gold test set exists:
   ```powershell
   .venv\Scripts\unmapped-ml train-ner-bilstm --seed 42 --output-dir artifacts/baselines/bilstm_crf_s42   # repeat for 43 and 44
   .venv\Scripts\unmapped-ml eval-ner-llm --shots 0          # free local model; repeat with --shots 5
   $env:LLM_API_KEY = "..."
   .venv\Scripts\unmapped-ml eval-ner-llm --backend api --model <model id> --shots 0 --allow-upload
   ```
   Reports go to `artifacts/baselines/`. The `api` backend works with any OpenAI-compatible service
   (default: Gemini) and sends post text to that company, so the approved data plan must allow it.
   The default local model is small; for the paper, also run a stronger one.

## 2. Make the bundle and upload it to Kaggle

```powershell
.venv\Scripts\python scripts\make_kaggle_bundle.py            # -> dist\unmapped-ml-bundle.zip
# add --include-raw only if a notebook must build datasets from raw posts
```

On Kaggle, go to **Datasets → New Dataset**, upload `unmapped-ml-bundle.zip` and name it
`unmapped-ml`. Set visibility to **Private**, because the data contains personal-data-derived
text. Kaggle extracts the zip by itself.

To update the bundle later, open the dataset, choose **New Version** and upload the new zip.

**No phone verification on Kaggle?** Use Google Colab instead: open colab.research.google.com,
choose **File → Upload notebook → `ml/colab/unmapped_colab.ipynb`**, set **Runtime → Change runtime
type → T4 GPU**, then **Runtime → Run all**. It asks for `unmapped-ml-bundle.zip`, trains all six
models in one run and downloads `artifacts.zip`. The zip leaves out the checkpoints and fp32 ONNX
files (about 5 GB); set `FULL = True` in the last cell to keep them. Then continue with section 4.

## 3. Run a notebook

1. Go to **Code → New Notebook**, then **File → Import Notebook** and choose
   `kaggle/01_m1_ner.ipynb`.
2. In the right panel, go to **Add Input → Your Datasets** and add `unmapped-ml`.
3. In **Settings**, set:
   - **Accelerator:** GPU T4 x2 for notebooks 01 and 02. Leave it off for notebook 03.
   - **Internet:** On. The notebook downloads `xlm-roberta-base` from Hugging Face.
   - **Persistence:** Files only (optional).
4. **Run All.** For long runs, use **Save Version → Save & Run All (Commit)**. The run then
   continues after you close the browser, and the outputs are saved with the version.
5. When it finishes, open **Output** and download `artifacts.zip`.

Repeat for `02_m2_classifier.ipynb` and `03_tabular_m3_m4_m5.ipynb`. Each notebook writes into
the same `artifacts/` layout, so you can merge the three zips.

## 4. Put the models into the project

1. **Download the outputs.** Get the `artifacts.zip` of each notebook run. The model folders
   (`m1_ner/`, `m2_classifier/`, `tabular/`) do not overlap between notebooks.
2. **Merge the registries.** Each notebook writes its own `registry.json`. Unzip each run
   into its own folder first (for example `dl\m1`, `dl\m2`, `dl\tab`), copy their model
   folders into `artifacts\`, then merge the registries. The newest entry for each model wins:
   ```powershell
   .venv\Scripts\unmapped-ml merge-registry dl\m1\registry.json dl\m2\registry.json dl\tab\registry.json --out artifacts\registry.json
   ```
3. **Check locally.**
   ```powershell
   .venv\Scripts\unmapped-ml discover --posts data\samples\posts_sample.jsonl --gazetteer data\gazetteer_seed.csv --out data\processed\candidates.jsonl
   # model_version in the output now names m1 / m2 / m3 instead of rules / heuristic
   ```
4. **Check that the API serves them.** Start the API, log in as admin and call
   `GET /api/v1/admin/ml/models`. Under `serving`, M4 and M5 should show their versions.
5. **Production (VPS).** The compose files mount `./ml/artifacts` read-only into the API
   container (`ML_ARTIFACTS_DIR=/ml/artifacts`).
   - Copy the folder to the server with
     `scp -r "Code Base/ml/artifacts" user@vps:/path/to/Code Base/ml/`.
   - Run `docker compose restart unmapped-api`.
   - Artifacts are git-ignored on purpose, because they are large binaries.
6. **Import new hidden-spot candidates** into the moderation queue:
   `cd services/api && python -m scripts.import_candidates ../../ml/data/processed/candidates.jsonl --region swat-malam-jabba`.

## 5. What to report in the paper (Track B only)

| Table | Source file |
|---|---|
| M1 P/R/F1 overall, per entity, per script, unseen entities, 95 % CI | `artifacts/m1_ner/test_report.json` → `model` |
| Rule baseline on the same test set | same file → `rule_baseline` |
| Ablations (no weak labels, no CRF, mBERT, MuRIL, 3 seeds) | `/kaggle/working/ablations/*.json` (notebook 01, section 2) |
| M2 macro-F1, confusion matrix, per script, text-only vs +tabular | `m2_classifier/test_report.json`, `baseline_report.json` |
| M3 AUC (95 % CI), PR-AUC, ECE, precision@k | `tabular/m3_credibility.meta.json` → `metrics` |
| M3b macro-F1, quadratic kappa, C→A errors | `tabular/m3_safety.meta.json` |
| M4 MAPE OSRM vs model (target: ≥ 30 % reduction) | `tabular/m4_travel_time.meta.json` |
| M5 MAE vs category median (target ≤ 15 min) | `tabular/m5_visit_duration.meta.json` |

Also fill one model card per model in `model_cards/`.

## Troubleshooting

| Problem | Fix |
|---|---|
| `assert src` fails in the setup cell | The dataset is not attached. Use **Add Input → Your Datasets → unmapped-ml**. |
| `CUDA: False` | Set **Settings → Accelerator → GPU**. A verified phone number is required. |
| Hugging Face download error | Set **Settings → Internet → On**. |
| CUDA out of memory | Reduce the batch size (for example `train-ner --batch-size 8`), or lower `max_length` in `configs/m1_ner.yaml`. |
| The run stops when the tab closes | Use **Save Version → Save & Run All (Commit)** instead of interactive mode. |
| Dev F1 stays near 0 | Check `dataset_stats.json`: the train set needs `B-PLACE` tags. The LR may also be too high for a large model; for `xlm-roberta-large` use `learning_rate: 1.5e-5`. |
| The API still shows `fallback` | `registry.json` is missing or its paths are wrong. Paths are relative to `artifacts/`, for example `tabular/m4_travel_time.txt`. |
