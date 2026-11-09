"""Convert the team's manual collection sheet (CSV) into posts JSONL.

CSV columns: source,url,author_handle,date,text,lat,lng
    python pipelines/manual_import.py collected.csv
"""

from __future__ import annotations

import csv
import hashlib
import sys

from common import MAX_SNIPPET, RAW, hash_author, write_jsonl

rows = []
with open(sys.argv[1], encoding="utf-8") as f:
    for r in csv.DictReader(f):
        geotag = [float(r["lat"]), float(r["lng"])] if r.get("lat") and r.get("lng") else None
        rows.append({
            "id": "man-" + hashlib.sha1(r["url"].encode()).hexdigest()[:12],  # URL itself is not stored
            "source": r["source"],
            "text": r["text"][:MAX_SNIPPET],
            "author_hash": hash_author(r["author_handle"]),
            "date": r.get("date") or None,
            "geotag": geotag,
        })
write_jsonl(rows, RAW / "manual_posts.jsonl")
print(f"appended {len(rows)} posts")
