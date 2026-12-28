# Ali Akbar: Machine Learning

**Project:** Unmapped
**Role:** data, model training, evaluation and the discovery pipeline
**Status (28 Dec 2026):** version 1 of all six models is trained; two of them run live in the backend

## 1. Goal

Read a post such as *"Malam Jabba se 20 min upar Zero Point gaye"* and answer:

1. Which place is mentioned?
2. Is it hidden or already known?
3. Where is it, roughly?
4. Can we trust it, and is it safe?

## 2. The models

| ID | Task | Model | Status |
|---|---|---|---|
| M1 | Find place names in text (NER) | XLM-RoBERTa + CRF | v1 trained, runs offline |
| M2 | Hidden, known or not a place | XLM-RoBERTa + 9 numeric features | v1 trained, runs offline |
| M3 | Credibility score, 0 to 1 | LightGBM | v1 trained, runs offline |
| M3b | Safety level A, B or C | LightGBM | v1 trained, runs offline |
| M4 | Real travel time on mountain roads | LightGBM | v1, **live** |
| M5 | Time needed at a place | LightGBM | v1, **live** |

A map-based locator and a clustering step connect them. These two use rules, not training.

## 3. Data used in version 1

**Real text: 658 snippets under open licences**

| Source | Snippets | Language |
|---|---|---|
| UCI Roman Urdu Data Set | 304 | Roman Urdu |
| Urdu Wikipedia | 197 | Urdu |
| English Wikivoyage | 157 | English |

We also use a **gazetteer** (list of known places) with 872 names.

**Generated (synthetic) data**

Real labelled posts about hidden spots do not exist yet, so we generated training sentences from templates in Urdu, Roman Urdu, English and mixed text. This let us build and check the whole system before data collection.

| Model | Training data in version 1 |
|---|---|
| M1 | 4,476 sentences: 648 real (labelled by rules) + 3,828 generated |
| M2 | 3,529 place mentions, mostly generated |
| M3, M3b, M4, M5 | Simulated records, to be replaced by field data |

**Planned real data**

| Data | Target |
|---|---|
| Public travel posts, labelled by two people | 5,000 |
| GPS trips, for M4 | 200 |
| Recorded visits, for M5 | 1,000 |
| Verified candidate places, for M3 | about 1,000 |

## 4. Pre-processing

1. Unicode normalisation (NFKC), so the same Urdu letter always has the same code
2. Remove links and usernames
3. Split hashtags: `#MalamJabba` becomes `Malam Jabba`
4. Shorten repeated letters: `boohhhht` becomes `boohht`
5. Unify Roman Urdu spellings: `jhil`, `jeel` and `jheel` become `jheel`
6. Detect the script of each word: Urdu or Latin
7. Remove near-duplicate posts (Jaccard similarity of 0.8 or more)
8. Split into words, keeping each word's position in the original text

## 5. Architecture

```
Post -> clean text -> M1 finds places -> M2 hidden or known -> locate
     -> merge repeated mentions -> M3 credibility -> admin checks -> app
```

### M1: place names
- **Labels:** PLACE (Zero Point), ANCHOR (Malam Jabba), ROUTE_HINT (20 min upar)
- XLM-RoBERTa reads the sentence. A CRF layer then picks the best label sequence and blocks impossible ones.
- **Settings:** learning rate 3e-5, batch size 16, up to 8 epochs with early stopping

### M2: hidden or known
- **Input:** the place name with nearby words, plus nine numeric features such as map match, number of authors and promotional wording
- **Two outputs:** the class, and whether the place is worth visiting

### Locating a place without coordinates
1. If the name is in the gazetteer, use that position (the place is already known).
2. If posts have GPS tags, use their middle point.
3. Otherwise start at the anchor and convert the route hint to a distance.

The result is a point **with an uncertainty radius**, not an exact location.

### M3 to M5: LightGBM
- **M3** has built-in rules: more independent authors can never lower the score, and more promotional wording can never raise it.
- **M4** predicts how much slower or faster the real drive is than the map estimate, using vehicle, month, hour and height gain.
- **M5** uses category, group size, pace, season and access difficulty.

## 6. What we chose, and what we did not

| We used | Not used | Reason |
|---|---|---|
| XLM-RoBERTa | English-only BERT | It understands Urdu script and English |
| XLM-RoBERTa base | The large version | The base version runs on a normal CPU |
| CRF on top | Separate choice for each word | Gives complete, valid place names |
| LightGBM | Deep network for number tables | Works well on small tables, fast, explainable |
| Our own trained models | ChatGPT for coordinates | It can invent places and locations |
| ONNX, partly int8 | Full int8 compression | Full compression changed results on 18 of 60 real sentences; ours changed none |

These are reasons for the design. Our comparison on real labelled posts will show whether XLM-RoBERTa is really the best choice. The baselines are ready: rules, TF-IDF, BiLSTM-CRF and a zero-shot language model.

## 7. What we tested

- The full pipeline ran on the 658 real snippets and gave **42 candidate places**. Some are wrong, which is why a person checks each one.
- M4 and M5 load and run on the live server. Until M4 is trained on real trips, it can lengthen a drive compared with our basic estimate but never shorten it.
- 41 automated ML tests pass.

**Accuracy:** not reported yet. Version 1 was tested on generated data, and that does not show real performance. We will report F1, AUC and time error on real labelled data.

## 8. Where AI is used, and where it is not

| Task | AI model? |
|---|---|
| Finding and classifying places | Yes, M1 and M2 |
| Credibility, safety, travel time, visit time | Yes, M3 to M5 |
| Building the trip plan | No, an optimizer |
| Coordinates | No, rules and map data |
| Final approval of a place | No, a person |

## 9. Tools

Python, PyTorch, Hugging Face Transformers, LightGBM, scikit-learn, ONNX Runtime and Label Studio. Notebooks for Kaggle and Google Colab are ready for GPU training.

## 10. Next steps

1. Get approval for data collection.
2. Collect real posts and label them with two people (target Cohen's kappa of 0.7 or more).
3. Retrain, compare with the baselines and report the real accuracy.
4. Collect GPS trips and visit times for M4 and M5.

## 11. What is new in this part

- Place detection made for **mixed Urdu, Roman Urdu and English travel text**
- Locating **unnamed or informal places** from phrases like "20 min upar"
- A credibility score with fixed common-sense rules
- Every model output is checked by a person before users see it
