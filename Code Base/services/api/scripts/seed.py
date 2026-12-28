"""Seed demo regions, places, guides, experiences and an admin user.

Usage: python -m scripts.seed [--admin-email x --admin-password y]
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import secrets
from pathlib import Path

from sqlalchemy import select

import app.db.models  # noqa: F401  (register all mappers)
from app.core.config import settings
from app.core.enums import (
    PlaceCategory,
    PlaceSource,
    SafetyTier,
    UserRole,
    VehicleType,
    VerificationStatus,
)
from app.core.security import hash_password
from app.db.geo import wkt_point
from app.db.session import SessionLocal
from app.modules.bookings.models import Experience, Guide
from app.modules.places.models import Place, PlaceAlias, PlacePhoto
from app.modules.regions.models import Region
from app.modules.users.models import User, UserPreferences
from app.modules.verification.service import slugify

DATA = Path(__file__).parent / "seed_data"

DEMO_GUIDES = [
    {
        "region": "swat-malam-jabba",
        "full_name": "Tariq Swati",
        "phone": "+92-345-9100211",
        "bio": "12 years guiding trekkers across Kalam, Mahodand, Gabin Jabba and hidden alpine passes.",
        "languages": ["Urdu", "Pashto", "English"],
        "specialties": ["4x4 Jeep Expeditions", "Hidden Waterfalls", "Alpine Lakes"],
        "vehicle_type": VehicleType.SUV_4X4,
        "daily_rate_pkr": 9500,
        "rating": 4.9,
        "trips_completed": 148,
    },
    {
        "region": "swat-malam-jabba",
        "full_name": "Bilal Yousafzai",
        "phone": "+92-346-9822310",
        "bio": "Local mountaineer based in Bahrain, specialist in Daral Lake & Malam Jabba ridge trails.",
        "languages": ["Urdu", "Pashto"],
        "specialties": ["Meadow Treks", "Winter Snow Safety", "Local Cuisine"],
        "vehicle_type": VehicleType.SUV_4X4,
        "daily_rate_pkr": 8000,
        "rating": 4.8,
        "trips_completed": 94,
    },
    {
        "region": "murree-galiyat",
        "full_name": "Kamran Abbasi",
        "phone": "+92-300-5114209",
        "bio": "Certified Galiyat forest guide covering Mushkpuri, Miranjani, Ayubia Pipeline and off-trail spots.",
        "languages": ["Urdu", "Pahari", "English"],
        "specialties": ["Family Hiking", "Bird Watching", "Pine Trails"],
        "vehicle_type": VehicleType.CAR,
        "daily_rate_pkr": 6500,
        "rating": 4.9,
        "trips_completed": 182,
    },
]

DEMO_EXPERIENCES = [
    {
        "region": "swat-malam-jabba",
        "slug": "swat-valley-hidden-gems-3d",
        "title": "Swat Valley & Hidden Springs",
        "subtitle": "Kalam, Mahodand, Malam Jabba & verified secret ridges",
        "description": "3-day curated journey pairing iconic Swat valleys with Unmapped-verified hidden spots.",
        "duration_days": 3,
        "price_pkr": 24999,
        "rating": 4.9,
        "review_count": 64,
        "category": "Valleys",
        "inclusions": [
            "Boutique resort stay",
            "Daily breakfast",
            "4x4 jeep transfers",
            "Local verified guide",
        ],
        "highlights": ["Mahodand Lake sunrise", "Gabin Jabba pine trail", "Zero Point ridge"],
        "is_featured": True,
    },
    {
        "region": "swat-malam-jabba",
        "slug": "malam-jabba-alpine-escape-2d",
        "title": "Malam Jabba Alpine Escape",
        "subtitle": "Chairlift views, snow ridges & Tauda Cheena springs",
        "description": "2-day crisp mountain retreat above Mingora with safe weather-checked routing.",
        "duration_days": 2,
        "price_pkr": 16500,
        "rating": 4.8,
        "review_count": 41,
        "category": "Mountains",
        "inclusions": ["Mountain lodge stay", "Breakfast & dinner", "Transport from Islamabad"],
        "highlights": ["Malam Jabba ski slopes", "Tauda Cheena hidden spring", "White Palace Marghuzar"],
        "is_featured": True,
    },
    {
        "region": "murree-galiyat",
        "slug": "galiyat-forest-trails-2d",
        "title": "Galiyat Secret Pine Trails",
        "subtitle": "Nathia Gali, Mushkpuri Top & Ayubia heritage walk",
        "description": "2-day peaceful escape avoiding Murree Mall Road traffic with verified forest trails.",
        "duration_days": 2,
        "price_pkr": 14500,
        "rating": 4.8,
        "review_count": 53,
        "category": "Hidden Gems",
        "inclusions": ["Cottage stay in Nathia Gali", "Breakfast", "Local forest guide"],
        "highlights": ["Mushkpuri secret meadow", "Pipeline Track walk", "Kuldana sunrise ledge"],
        "is_featured": True,
    },
]


DEMO_PASSWORDS = {"1234", "ChangeMe123"}  # public: they are in this repository


def resolve_admin_password(configured: str | None, environment: str) -> str:
    """The demo password works on a developer machine only. Elsewhere a missing or demo
    ADMIN_PASSWORD locks the account (random password) until a real one is configured."""
    if environment in ("local", "test"):
        return configured or "1234"
    if not configured or configured in DEMO_PASSWORDS:
        print("WARNING: ADMIN_PASSWORD is missing or a demo password; admin login is locked.")
        return secrets.token_urlsafe(32)
    return configured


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
            renamed = select(PlaceAlias.place_id).where(PlaceAlias.alias == p["name"])
            if await s.scalar(
                select(Place.id).where((Place.name == p["name"]) | Place.id.in_(renamed)).limit(1)
            ):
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

        guides_added = 0
        for g in DEMO_GUIDES:
            if await s.scalar(select(Guide.id).where(Guide.full_name == g["full_name"])):
                continue
            s.add(Guide(region_id=region_ids[g["region"]], **{k: v for k, v in g.items() if k != "region"}))
            guides_added += 1

        exps_added = 0
        for e in DEMO_EXPERIENCES:
            if await s.scalar(select(Experience.id).where(Experience.slug == e["slug"])):
                continue
            s.add(
                Experience(region_id=region_ids[e["region"]], **{k: v for k, v in e.items() if k != "region"})
            )
            exps_added += 1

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
            f"Seeded {len(regions)} regions, {added} places, {photos_added} photos, "
            f"{guides_added} guides, {exps_added} experiences, admin={admin_email}"
        )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--admin-email", default=os.getenv("ADMIN_EMAIL", "admin@unmapped.pk"))
    ap.add_argument("--admin-password", default=os.getenv("ADMIN_PASSWORD"))
    a = ap.parse_args()
    asyncio.run(seed(a.admin_email, resolve_admin_password(a.admin_password, settings.environment)))
