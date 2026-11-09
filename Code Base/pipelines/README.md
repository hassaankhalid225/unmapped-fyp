# Pipelines (data ingestion)

| Script | Input | Output | Schedule |
|---|---|---|---|
| `osm_gazetteer.py` | Overpass API (OSM) | `ml/data/gazetteer.csv` (known places = "not hidden") | monthly |
| `youtube_collect.py` | YouTube Data API v3 (key) | `ml/data/raw/youtube_posts.jsonl` | weekly |
| `manual_import.py` | CSV filled by the team from public posts | `ml/data/raw/manual_posts.jsonl` | ad hoc |
| `hazard_advisories.py` | NDMA/PMD/NHMP advisory text (pasted or saved HTML/TXT) | JSON alerts → `POST /admin/hazards` | daily (review before publish) |

Then: `unmapped-ml discover …` → `services/api: python -m scripts.import_candidates …` → moderators verify in the admin panel.

Rules: logged-out public content only, hash author handles, store text snippets ≤ 280 chars, never images (Research/07-Ethics-Data-Collection.md).
