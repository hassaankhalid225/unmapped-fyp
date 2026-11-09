"""Alembic async environment. URL comes from app settings (single source of truth)."""

from __future__ import annotations

import asyncio

from sqlalchemy.ext.asyncio import create_async_engine

from alembic import context
from app.core.config import settings
from app.db.models import Base

target_metadata = Base.metadata

# PostGIS/tiger tables are managed by extensions, not by us.
EXCLUDED_TABLES = {"spatial_ref_sys", "topology", "layer"}


# Spatial (GiST) and trigram indexes are hand-written in migrations; don't let autogenerate drop them.
MANUAL_INDEX_SUFFIXES = ("_gist", "_trgm")


def include_object(obj, name, type_, reflected, compare_to):
    if type_ == "table" and name in EXCLUDED_TABLES:
        return False
    return not (type_ == "index" and reflected and name and name.endswith(MANUAL_INDEX_SUFFIXES))


def do_run(connection) -> None:
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        include_object=include_object,
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


async def run_online() -> None:
    engine = create_async_engine(settings.database_url)
    async with engine.connect() as conn:
        await conn.run_sync(do_run)
    await engine.dispose()


if context.is_offline_mode():
    context.configure(url=settings.database_url, target_metadata=target_metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()
else:
    asyncio.run(run_online())
