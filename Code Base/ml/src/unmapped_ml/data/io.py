from __future__ import annotations

import json
from collections.abc import Iterable, Iterator
from pathlib import Path

from unmapped_ml.data.schemas import Post


def read_posts(path: str | Path) -> Iterator[Post]:
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            yield Post(
                id=r["id"],
                source=r["source"],
                text=r["text"],
                author_hash=r["author_hash"],
                date=r.get("date"),
                geotag=tuple(r["geotag"]) if r.get("geotag") else None,
                lang_hint=r.get("lang_hint"),
            )


def write_jsonl(rows: Iterable[dict], path: str | Path) -> int:
    n = 0
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            n += 1
    return n


def read_jsonl(path: str | Path) -> list[dict]:
    """Plain JSONL reader (no torch import) for dataset rows."""
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]
