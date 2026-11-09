"""Import ML candidates (ml/pipeline.py output) into spot_candidates for moderation.

Usage: python -m scripts.import_candidates path/to/candidates.jsonl --region swat-malam-jabba
"""

from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path

from sqlalchemy import select

import app.db.models  # noqa: F401  (register all mappers)
from app.db.geo import wkt_point
from app.db.session import SessionLocal
from app.modules.regions.models import Region
from app.modules.verification.models import SpotCandidate


async def run(rows: list[dict], region_slug: str) -> None:
    async with SessionLocal() as s:
        region_id = await s.scalar(select(Region.id).where(Region.slug == region_slug))
        if region_id is None:
            raise SystemExit(f"unknown region {region_slug}")
        n = 0
        for r in rows:
            s.add(
                SpotCandidate(
                    region_id=region_id,
                    name=r["name"],
                    location=wkt_point(r["lat"], r["lng"]) if r.get("lat") is not None else None,
                    uncertainty_m=r.get("uncertainty_m"),
                    mention_count=r.get("mention_count", 1),
                    distinct_authors=r.get("distinct_authors", 1),
                    evidence=r.get("evidence", []),
                    ml_scores=r.get("ml_scores", {}),
                    credibility=r.get("credibility"),
                    model_version=r.get("model_version"),
                )
            )
            n += 1
        await s.commit()
        print(f"imported {n} candidates into {region_slug}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--region", required=True)
    a = ap.parse_args()
    lines = Path(a.path).read_text(encoding="utf-8").splitlines()
    asyncio.run(run([json.loads(x) for x in lines if x.strip()], a.region))
