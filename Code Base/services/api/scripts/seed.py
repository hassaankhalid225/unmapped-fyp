"""Seed demo regions, places and an admin user.  Usage: python -m scripts.seed [--admin-email x --admin-password y]"""

from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path

from sqlalchemy import select

import app.db.models  # noqa: F401  (register all mappers)
from app.core.enums import PlaceCategory, PlaceSource, SafetyTier, UserRole, VerificationStatus
from app.core.security import hash_password
from app.db.geo import wkt_point
from app.db.session import SessionLocal
from app.modules.places.models import Place, PlacePhoto
from app.modules.regions.models import Region
from app.modules.users.models import User, UserPreferences
from app.modules.verification.service import slugify

DATA = Path(__file__).parent / "seed_data"


async def seed(admin_email: str, admin_password: str) -> None:
    regions = json.loads((DATA / "regions.json").read_text())
    places = json.loads((DATA / "places.json").read_text())
    async with SessionLocal() as s:
        region_ids: dict[str, object] = {}
        for r in regions:
            existing = await s.scalar(select(Region).where(Region.slug == r["slug"]))
            if existing is None:
                mn_lng, mn_lat, mx_lng, mx_lat = r["bbox"]
                existing = Region(
                    slug=r["slug"],
                    name=r["name"],
                    center=wkt_point(*r["center"]),
                    bbox=f"SRID=4326;POLYGON(({mn_lng} {mn_lat},{mx_lng} {mn_lat},{mx_lng} {mx_lat},{mn_lng} {mx_lat},{mn_lng} {mn_lat}))",
                )
                s.add(existing)
                await s.flush()
            region_ids[r["slug"]] = existing.id

        added = 0
        for p in places:
            if await s.scalar(select(Place.id).where(Place.name == p["name"])):
                continue
            s.add(
                Place(
                    region_id=region_ids[p["region"]],
                    name=p["name"],
                    slug=slugify(p["name"]),
                    category=PlaceCategory(p["category"]),
                    description=p.get("description"),
                    location=wkt_point(p["lat"], p["lng"]),
                    is_hidden=p.get("hidden", False),
                    credibility=p.get("credibility", 0.9),
                    safety_tier=SafetyTier(p.get("safety", "A")),
                    access_difficulty=p.get("access", 1),
                    best_months=p.get("months", []),
                    visit_duration_min=p.get("visit", 45),
                    opening_hours=p.get("hours"),
                    entry_fee_pkr=p.get("fee", 0),
                    popularity=p.get("popularity", 0.5),
                    verification_status=VerificationStatus.VERIFIED,
                    source=PlaceSource.ML if p.get("hidden") else PlaceSource.ADMIN,
                )
            )
            added += 1

        await s.flush()
        photos = json.loads((DATA / "photos.json").read_text(encoding="utf-8"))
        photos_added = 0
        for name, photo in photos.items():
            place_id = await s.scalar(select(Place.id).where(Place.name == name))
            if place_id is None or await s.scalar(
                select(PlacePhoto.id).where(PlacePhoto.place_id == place_id)
            ):
                continue
            s.add(PlacePhoto(place_id=place_id, source="wikimedia", **photo))
            photos_added += 1

        existing_admin = await s.scalar(select(User).where(User.email == admin_email))
        if not existing_admin:
            s.add(
                User(
                    email=admin_email,
                    full_name="Unmapped Admin",
                    role=UserRole.ADMIN,
                    password_hash=hash_password(admin_password),
                    preferences=UserPreferences(),
                )
            )
        else:
            existing_admin.password_hash = hash_password(admin_password)
        await s.commit()
        print(
            f"Seeded {len(regions)} regions, {added} new places, {photos_added} photos, admin={admin_email}"
        )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--admin-email", default="admin@unmapped.pk")
    ap.add_argument("--admin-password", default="1234")
    a = ap.parse_args()
    asyncio.run(seed(a.admin_email, a.admin_password))
