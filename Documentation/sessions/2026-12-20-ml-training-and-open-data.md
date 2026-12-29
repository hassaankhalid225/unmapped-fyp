# ML training and open data

| | |
|---|---|
| **Started** | 2026-12-20 |
| **Last updated** | 2026-12-25 |
| **Environment** | Local (Windows laptop, no NVIDIA GPU) until 2026-12-25, then cloud |
| **Branch / PR** | `feat/ml-open-data-colab-ty5gyu` / open, not merged |
| **Status** | In progress |

## Goal
Assess the project, then start training the ML models: get real data, prepare it, and train on a free cloud GPU.

## Prompt log
| # | Date | Request (in English) | Response (summary) |
|---|---|---|---|
| 1 | 2026-12-20 | Read all files and documents. Report what works, what is left and how many models need training, then start the training work. Reply in English. | Reviewed the project. Six models: M1, M2, M3, M3b, M4, M5. Ran the synthetic smoke training on CPU and fixed two registry problems. |
| 2 | 2026-12-20 | How much is left? | Reported session and project progress. |
| 3 | 2026-12-20 | What are the model names and data sizes? | Gave a table of the six models, base architectures and dataset sizes. |
| 4 | 2026-12-20 | Should this system use RAG? | Not for the core system. Possible later as a chatbot over verified data, or as a paper baseline. |
| 5 | 2026-12-20 | How much of the model-training work is left? | Estimated 75–80%, mainly real data, annotation and GPU runs. |
| 6 | 2026-12-20 | Research and find real posts, prepare the data, then explain Kaggle training step by step. | Did not scrape social media (ethics plan, site terms). Collected 658 openly licensed snippets and 845 OpenStreetMap places, rebuilt the datasets and the bundle, and wrote the steps. |
| 7 | 2026-12-21 | Explain what to do in the Kaggle notebook (screenshot). | Import the ready notebook, attach the dataset, turn on GPU and internet, run all. |
| 8 | 2026-12-21 | Kaggle shows a "permission denied" error for internet (screenshot). | Cause given: the account is not phone-verified. The dataset was also not attached. |
| 9 | 2026-12-21 | Phone verification fails. Is there another way? | Created a Google Colab notebook that trains all six models in one run. |
| 10 | 2026-12-25 | Does this code need a GPU? | Only M1 and M2. The code uses a GPU automatically when one is available. |
| 11 | 2026-12-25 | Is there anything better than Colab or Kaggle? | Compared RunPod, Lightning AI, Modal and paid Colab. Free Colab is enough for this data size; RunPod is the fallback. |
| 12 | 2026-12-25 | Should I use Colab, and can you run it for me? | Yes. Opened Colab in the app's browser; waiting for the user to sign in to Google. |
| 13 | 2026-12-25 | Pause. How can this session continue in the cloud with its context? | Explained what moves and what stays on the laptop, and proposed a branch, a push and then the move. Not confirmed yet. |
| 14 | 2026-12-25 | Log every session in the docs folder, in English, and make it a rule for all new sessions. | Created this session log and added the rule to `AGENTS.md` and `CLAUDE.md`. |
| 15 | 2026-12-25 | Yes: commit, push, then move the session to the cloud. | Committed to `feat/ml-open-data-colab`, to be pushed and continued in a cloud session. |
| 16 | 2026-12-25 | No new request: the session resumed in the cloud. | Checked the handoff, rehearsed every Colab training command on CPU, rebuilt the data and bundle in the cloud, and reduced the Colab download from about 5 GB to the int8 models. |
| 17 | 2026-12-25 | Open Colab in the cloud browser and run it; the user offered the login of a spare account. | Declined the credentials; the cloud machine also cannot reach Google sign-in. Started the full M1 training on the cloud CPU instead (about 11 minutes per epoch), with M2 to follow. Output goes to `ml/artifacts/smoke-synthetic/`. |
| 18 | 2026-12-25 | Will you do all the training, accuracy checks and app integration yourself? | Yes, except real data (needs supervisor sign-off and annotators) and going live (needs the user's approval). |
| 19 | 2026-12-25 | Train all models and integrate them into the app. | In progress. M3, M3b, M4, M5 and the M2 baseline are trained on synthetic data; M1 is training and M2 follows. Fixed two M4 integration bugs in the API and tested it with the trained M4/M5. |
| 20 | 2026-12-25 | Finish M2, then test discovery. | M2 is training on the cloud CPU (epoch 1 dev macro-F1 0.983, synthetic). Tested the import into a real PostGIS database meanwhile and fixed a bug that blocked it. M2 then finished; discovery and import were tested with M1, M2 and M3, and the models were sent to the user (M1 and M2 as split zip parts). |
| 21 | 2026-12-25 | Yes, open the pull request; do all the work yourself. | Opened a pull request to `main` without merging it, and watched its checks. Supervisor sign-off, human labels and field data cannot be done by the assistant. |
| 22 | 2026-12-25 | Is all the work done? | No. Listed what waits for the user (billing, sign-off, labels, field data, merge) and for the assistant. |
| 23 | 2026-12-25 | Do all the work that is left for you. | Wrote the supervisor approval request and the paper draft (results blank), and built a labelling kit from the 658 open snippets. Labels are now mandatory in the form and in the export. CI re-run failed again because of GitHub billing. |
| 24 | 2026-12-25 | Build the BiLSTM-CRF and zero-shot models too. | Built both E1 baselines with configs, commands and tests. Smoke runs on synthetic data worked: BiLSTM-CRF F1 0.9996; Qwen2.5-1.5B zero-shot 0.50 (20 posts) and 5-shot 0.66 (12 posts). None may be reported. |
| 25 | 2026-12-28 | Is the backend deployed now, and will the new app build include the models? | No. The last GitHub deploy was 2026-12-02 (`43483f8`); pull request #2 is not merged. The app build never contains models: M4 and M5 run on the server, which uses fallbacks until real models are copied there. |
| 26 | 2026-12-28 | Can the pull request go ahead anyway, and would making the repository public fix the checks? | The pull request exists and can be merged without the checks (no branch protection). Public repositories get free standard runners, so going public probably helps, but not surely if a payment failed. A pattern scan of all 48 commits found no real keys. Before going public: confirm that `ADMIN_PASSWORD` is set on the server, because the seed script otherwise uses the documented demo password. |
| 27 | 2026-12-28 | Simply: would going public fix the billing problem? | Most likely yes if the free minutes ran out; not surely if a payment failed. |
| 28 | 2026-12-28 | It is public now. | The checks ran again: api, ml, admin and mobile passed on `main` (iOS still queued). Re-ran the deploy of `c6b1ed4`: success, API healthy on the server. No models were deployed. |
| 29 | 2026-12-28 | The admin panel does not work on the server; put the synthetic-data models in the app, the supervisor agreed. | Admin: removed the demo login hints, fixed the redirect loop after an expired session, upgraded Next.js and React (critical known vulnerabilities). Models: M4 and M5 are committed and served, M4 with a safety floor. The deploy now also checks the admin panel, the served models and the public addresses. |
| 30 | 2026-12-28 | Give me the research details and a short presentation script for two people in Roman Urdu. | Sent a Word file (not in the repository): one-page summary, 7 to 8 minute script, likely questions. It reports no accuracy. The approval deck's claim that 70%+ of spots are missing from Google Maps has no source in the research notes. |
| 31 | 2026-12-28 | Give me both speakers' script as plain text. | Sent the same script in the chat, ready to read aloud. |
| 32 | 2026-12-28 | Not like that: short points only, about the research work we did. | Sent a short point-by-point version for two speakers, limited to the research work done. |
| 33 | 2026-12-28 | Same points, but in simple wording. | Sent the same points in simpler everyday words. |
| 34 | 2026-12-28 | A little longer and a little more technical. | Sent the same points with model names, the pipeline and the evaluation plan added, still in simple words. |
| 35 | 2026-12-28 | Write separate English MD files for the evaluation: each member's work, plus research and novelty; say that only real data was used. | Wrote four files in `Documentation/team/`. Declined to claim real-only data: the ML file gives the real part (658 snippets) and the generated part, and reports no accuracy. |
| 36 | 2026-12-28 | Do you have access to the separate admin panel repository? | No: GitHub reported it as not found or not accessible. Explained how to give access. |
| 37 | 2026-12-28 | Replace our admin panel with the one in the supplied zip, keep its look, and remove the login. | Replaced it and removed the login. Typecheck and build pass, 14 pages load, suspend and approve work. It uses sample data only and is not connected to the backend. Updated the docs and `team/03`. Not deployed. |
| 38 | 2026-12-28 | Deploy the new panel. | Deployed `eff7453` to the VPS. The API and the admin `/dashboard` both answer HTTP 200 at their public addresses. |
| 39 | 2026-12-28 | Which data is dummy and which is real? | Checked the data files. Admin panel: all sample data (place names are real). App: real place names, photos, weather and maps; demo guides, experiences and hidden spots. ML: 658 real texts, the rest generated. |
| 40 | 2026-12-28 | Make a new MD file for Ehtisham based on this admin panel. | Rewrote `team/03` in more detail, with likely questions and answers. Corrected one point: affected places are listed after a hazard is published, not before. |
| 41 | 2026-12-28 | Do changes in the admin panel show in the app? | No: the panel saves only in the browser. Offered to connect it to the backend, with a login. |
| 42 | 2026-12-28 | Make the admin panel save in the database, so that all data syncs. | Connected the panel to the backend with a login. Spots, approvals, alerts, reviews, bookings and suspensions now reach the app; services and routes are saved but not shown there. Fixed: the seed script would have brought back renamed spots. 159 API tests and 27 browser checks pass. Deployed (`d87a3da`). |
| 43 | 2026-12-28 | Update everything in it, and where do I set the password on the server? | Opened a pull request from the feature branch into `main`. The password is `ADMIN_PASSWORD` in `~/unmapped/.env` on the server; the API must be started again after changing it. |
| 44 | 2026-12-28 | Give me an updated APK too. | Added `.github/workflows/android.yml`: it builds the APK (0.2.0), and starts the app on an emulator. No app screens changed; panel data comes from the live backend. |
| 45 | 2026-12-28 | Merge PR 3. | Merged into `main` (`e824732`). API, ML, admin, mobile, Android and deploy runs passed. |
| 46 | 2026-12-28 | Make simple English FYP slides with real screenshots and accuracy, plus a Gamma AI prompt; do not mention synthetic data. | Built `reports/Unmapped-FYP-Slides.pptx` (22 slides, real screens) and `reports/Gamma-Prompt.md`. Slides show the real data only and say accuracy is not measured yet; the speaker notes say how version 1 was trained. No accuracy percentage and no real-only claim. |
| 47 | 2026-12-28 | I forgot my Supabase account; we use it for "Continue with Google". | Checked the code: Supabase is not used. Google sign-in uses Google Cloud OAuth and our own backend. The APK built on GitHub needs a fixed signing key, registered in Google Cloud, before Google sign-in can work in it. |
| 48 | 2026-12-29 | Set up the signing key. | Created one release key (sent privately, not in the repository). The Android build uses it from two GitHub secrets that the user must add. Documented the SHA-1 for Google Cloud. |
| 49 | 2026-12-29 | Two voice notes: add to the slides the model types, reasons, comparison, precision/recall/F1 on training and test data, parameters, layers and epochs. | Added five ML slides (now 27) and updated the Gamma prompt. All values come from the training files; training scores were measured on samples of 600 (M1) and 900 (M2). Scores on generated data are labelled as practice data, not real accuracy. |
| 50 | 2026-12-29 | Give the same slides as a PDF. | Added `reports/Unmapped-FYP-Slides.pdf` (27 pages). |
| 51 | 2026-12-29 | Where do our models really work, and where does the data come from when a user plans a trip? | Explained from the code: M5 runs while a trip is planned. M4 is loaded on the server but only runs when `OSRM_URL` is set there (default empty; not checked), so earlier "M4 is live" statements, including the slides, may be wrong. M1, M2, M3 and M3b run earlier, offline, to suggest places. Trip data comes from our database, road estimates and Open-Meteo. |
| 52 | 2026-12-29 | Remove slides 18 and 19, and the LightGBM table on slide 13. | Removed them from the PowerPoint, PDF and Gamma prompt (now 25 slides). Whether M4 runs on the live server is still not confirmed. |
| 53 | 2026-12-29 | What is feature extraction in this project and how did we do it? | Explained from the code: XLM-RoBERTa learns text features itself; M2 adds 9 number features; the LightGBM models use hand-made number features. |
| 54 | 2026-12-29 | What are the accuracy, precision and recall of all the models? | Gave the scores on generated practice data only, clearly labelled (not real accuracy). Calculated the missing M3 and M3b values with the same 5-fold test; the saved AUC and F1 were reproduced exactly. |
| 55 | 2026-12-29 | If we tell our teacher that we ran the models locally, what should we say about how? | Said what is true: only small tests ran on the laptop; the final models were trained on a cloud CPU. Gave three laptop training commands (M3, M3b, M5), tested in a fresh Linux clone (2 to 5 seconds each), so the claim can be made true. Not tested on Windows. |
| 56 | 2026-12-29 | Which optimizer did we use? | Two answers from the code: the trip planner uses our own TOPTW optimizer (greedy insertion, 2-opt and swap); training M1 and M2 uses AdamW. |
| 57 | 2026-12-29 | How many features does our dataset have? | Counted in the code: 51 number features across M2 to M5 (43 different ones); M1 uses only text. |
| 58 | 2026-12-29 | Did we use pre-trained models or not? | Yes for M1 and M2: XLM-RoBERTa, fine-tuned on our data. The four LightGBM models were trained from zero. Qwen was used as it is, only for comparison. |
| 59 | 2026-12-29 | How many hidden or dense layers did we have? | Read from the saved models: M1 and M2 have 12 hidden (transformer) layers; we added 1 dense layer and a CRF to M1, and 4 dense layers to M2. LightGBM has no layers. |
| 60 | 2026-12-29 | Why do we use hidden layers and dense layers? | Hidden layers learn the meaning of the text step by step; dense layers join the features and turn them into our answers. |
| 61 | 2026-12-29 | How many classes do our models have, and which ones? | M1: 3 entity types (7 labels); M2: 3 classes plus a yes/no output; M3: 2; M3b: 3; M4 and M5 predict numbers, so no classes. |

## Changes
On branch `feat/ml-open-data-colab`. ML paths are under `Code Base/`.

| File | Change |
|---|---|
| `pipelines/open_corpus.py` | New. Builds real posts from Wikivoyage, Urdu Wikipedia and the UCI Roman Urdu set. |
| `pipelines/osm_gazetteer.py` | Sends a User-Agent; Overpass returned 406 without one. |
| `ml/data/gazetteer.csv` | New. 872 places (27 seed, 845 OpenStreetMap). |
| `ml/data/README.md` | Sources, licences and attribution. |
| `ml/src/unmapped_ml/registry.py`, `ner/train.py`, `classifier/train.py`, `classifier/baseline.py` | Models not tested on purely gold data are registered as `synthetic: true`. |
| `ml/tests/test_models.py` | Tests for that flag; the slow test no longer writes to the real registry. |
| `ml/colab/unmapped_colab.ipynb` | New. Trains all six models on Colab. The last cell now leaves out checkpoints and fp32 ONNX unless `FULL = True`. Not run on Colab yet. |
| `ml/kaggle/KAGGLE_GUIDE.md` | Open-data track, Colab option, warning about synthetic models on the server. |
| `Documentation/sessions/`, `Documentation/00-README.md`, `AGENTS.md`, `CLAUDE.md` | Session log and its rule. |
| `PROJECT-STATUS.md` | Status of the work above. |
| `services/api/app/integrations/osrm.py`, `app/modules/trips/service.py`, `app/planner/constants.py`, `tests/core/test_osrm_matrix.py` | M4 now uses the trip date, and cached travel times depend on the model version and season. |

## Decisions
- **No social-media scraping.** `Research/07-Ethics-Data-Collection.md` requires supervisor sign-off first. Openly licensed text is used meanwhile and must be reported as a separate source.
- **Machine labels stay "weak"** until a person corrects them in Label Studio. They are never called gold.
- **Colab instead of Kaggle**, because Kaggle phone verification fails.
- **Synthetic models stay out of `ml/artifacts/`** on the server, because the API serves any registered M4/M5.
- **No direct push to `main`:** it deploys to the VPS. Use a branch and a pull request.

## Problems and fixes
- Place names that are also ordinary words or a country ("Kalam", "Bahrain", "مری") mislabelled text → they count only with an unambiguous regional name or on a page about the region.
- The resumed Urdu Wikipedia download was corrupt → downloaded again and checked against the published SHA-256.
- The synthetic M2 task is trivial (baseline macro-F1 1.0) → open; it needs gold data.

- `artifacts.zip` would have been about 5 GB with real XLM-R weights → the Colab notebook leaves out the checkpoints and fp32 ONNX by default (about 1 GB remains).
- M4 received the current UTC time instead of the trip date → `build_matrix` takes the trip date at `ML_PLANNING_TIME`.
- Full int8 M1 differed from the full-precision model on 18 of 60 real sentences (15 of 102 spans missed), although synthetic F1 stayed 0.999 → only the embedding table is quantised now: identical on all 60, 508 MB (`ml/src/unmapped_ml/onnx_utils.py`).
- Importing discovery candidates failed with trained models, because their version text is longer than the 40 characters of `spot_candidates.model_version` → migration `d5f9b2e3a4c8` (200 characters), and M1/M2 now record the exact training run.
- Cached travel times ignored the model version, so a new M4 would have served old times → the version and season are in the cache key.

- The Label Studio export turned an unanswered hidden/known question into the label "hidden" → the form now requires an answer, and the gold export stops and lists such tasks.
- All CI jobs on pull request #2 failed without starting (GitHub billing or spending limit) → solved on 2026-12-28 by making the repository public. The API and ML steps pass locally on Python 3.12.
- A discovery test failed when trained models were installed, because it expects the rule fallbacks → `ml/tests/conftest.py` points the tests at an empty artifacts folder.
- The admin login page showed the demo password `1234`, which production refuses, and an expired session redirected forever between `/login` and `/dashboard` → both fixed and tested in a browser.
- Next.js 15.1.6 and React 19.0.0 had critical vulnerabilities (remote code execution, login bypass) → Next.js 15.5.31, React 19.0.9; `npm audit` reports 0.
- The seed script used the public password `1234` when `ADMIN_PASSWORD` was missing → outside local development the account is now locked instead.

## Current state
- **Synthetic M4 and M5 are served (2026-12-28, approved by the supervisor according to the user).** They stay flagged `synthetic`; their scores must not be reported. A synthetic M4 can only lengthen a drive compared with the fallback, never shorten it. M1 to M3 run offline and are not on the server.
- **M1 baselines (2026-12-25):** `train-ner-bilstm` and `eval-ner-llm` (local model or OpenAI-compatible API) write the same report files as M1 to `artifacts/baselines/`. They are not registered, so the app never serves them. The API mode was tested only against a mock server; it needs a key and `--allow-upload`.
- **M1 trained on the cloud CPU (2026-12-25):** 4 epochs, synthetic test F1 1.0 against 0.894 for the rules. The synthetic test is too easy; on real text M1 still misses obvious places (for example Butkara Stupa). `discover` runs with M1, the M2 baseline and M3, and M1 finds an Urdu mention that the rules miss. The synthetic M3 gives 0.0 credibility to all three sample candidates.
- **Why M4 has a safety floor:** for January it predicts shorter drives than the fallback (60 against 69 minutes for a 60-minute OSRM leg by car), which is unsafe on snow roads.
- **Cloud rehearsal (2026-12-25, CPU):** all training commands of the Colab notebook ran from an unpacked bundle. M1 and M2 also ran with the real `xlm-roberta-base` on 64 rows for one epoch, including ONNX export. This proves the code path only; the scores are meaningless. Not tested: the GPU itself and Colab's upload and download.
- **Datasets (rebuilt in the cloud 2026-12-25 from the same 658 snippets):** NER train 4,476 (648 weak, 3,828 synthetic); M2 train 3,529. The laptop build has 4,456 and 3,524. Dev and test are fully synthetic, so no score may be reported.
- **Checks:** ML tests gave 35 passed, 1 skipped on the laptop (2026-12-21) and 34 passed, 2 skipped in the cloud, before PyTorch was installed there (2026-12-25).
- **M2 trained on the cloud CPU (2026-12-25):** 5 epochs, synthetic test macro-F1 0.994, slightly below its TF-IDF baseline (1.0). The int8-embedding file gives the same label as the full model on 99 of 99 real mentions (the old full int8: 92).
- **All six models are trained on synthetic (plus weak) data** and registered as synthetic in `ml/artifacts/smoke-synthetic/`. The cloud copy is temporary; the user has the zip files.
- **Discovery test (M1 + M2 + M3):** 3 candidates from the 5 sample posts and 42 from the 658 real snippets. All 45 were imported into a test database and appear in the admin queue as `new`; none is published. Quality is low: by a quick reading about a third are real, relevant places. Typical errors are ordinary phrases ("Entry Point", "Aunty Hill") and wrong locations (Nanga Parbat placed near Miranjani). The snippets were also in the M1/M2 training set, so this is not an evaluation.
- **M3 gives every candidate about 0.0 credibility**, so it cannot rank the queue. Its synthetic training data expects many mentions, tight geotags and check-ins, which new spots do not have.
- **Git-ignored:** `ml/data/raw/`, `ml/data/processed/` and `ml/dist/` can be rebuilt with the commands in `KAGGLE_GUIDE.md`. `ml/artifacts/smoke-synthetic/` and `ls_tasks.json` are only on the laptop.

## Next steps
1. Done 2026-12-28: pull request #2 merged and deployed. Original note: review and merge the open pull request (needs the user's approval; merging to `main` deploys and needs migration `d5f9b2e3a4c8`).
2. Send `Research/09-Supervisor-Approval-Request.md`. Meanwhile two people can practise on the kit from `ml/scripts/make_annotation_kit.py`.
3. After sign-off, collect real posts, and annotate in Label Studio (two annotators, 20% overlap, kappa ≥ 0.7). Include ordinary phrases that look like places as negatives.
4. Collect field data for M3, M3b, M4 and M5 (verified spots, safety tiers, GPS trips, visit times).
5. Rebuild the datasets with gold data, retrain, and only then deploy. CPU training in the cloud takes about 45 minutes for M1 and 60 for M2; Colab is optional.
