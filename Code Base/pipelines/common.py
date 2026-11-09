"""Shared helpers for ingestion scripts."""

from __future__ import annotations

import hashlib
import hmac
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]  # Code Base/
RAW = ROOT / "ml" / "data" / "raw"
SALT = os.environ.get("HASH_SALT", "change-me-too").encode()
MAX_SNIPPET = 280

# Bounding boxes of MVP regions: (min_lat, min_lng, max_lat, max_lng)
REGIONS = {
    "swat-malam-jabba": (34.55, 72.05, 35.85, 72.95),
    "murree-galiyat": (33.80, 73.25, 34.15, 73.55),
}


def hash_author(handle: str) -> str:
    """Same HMAC as services/api app/core/security.hash_author_handle."""
    return hmac.new(SALT, handle.lower().encode(), hashlib.sha256).hexdigest()


def write_jsonl(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
