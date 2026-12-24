# Data (not committed)

`data/raw/` and `data/processed/` are git-ignored. Only `data/samples/` (5 **synthetic** demo posts) is in the repo.
## Committed reference data
`gazetteer.csv` holds the 27 seed places plus 845 places from OpenStreetMap
(`pipelines/osm_gazetteer.py`, 2026-12-21). Hotels, information boards and direction
notes are removed, along with 23 village names that are also common Roman-Urdu words
(e.g. "Gaya", "Band"). OSM data © OpenStreetMap contributors, ODbL 1.0.

## Open corpus (`data/raw/posts_open.jsonl`, not committed)
Built by `pipelines/open_corpus.py`; 658 snippets ≤ 280 chars:

| source | posts | licence | attribution |
|---|---|---|---|
| English Wikivoyage dump | 157 | CC BY-SA 4.0 | Wikivoyage contributors |
| Urdu Wikipedia (wikimedia/wikipedia 20231101.ur) | 197 | CC BY-SA 3.0 | Wikipedia contributors |
| UCI Roman Urdu Data Set (doi:10.24432/C58325) | 304 | CC BY 4.0 | Z. Sharf, 2018 |

This is encyclopaedia, guide and general comment text, not travel posts. Report it as a
separate source and never as social media. Its labels are weak (machine) labels until a
person corrects them in Label Studio.

Collection rules are in `Research/07-Ethics-Data-Collection.md`: public, logged-out content only; author handles hashed; no images stored.
