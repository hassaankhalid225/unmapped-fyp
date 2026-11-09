"""Test configuration. Integration tests need PostgreSQL+PostGIS (see TEST_DATABASE_URL)."""

from __future__ import annotations

import os

os.environ.setdefault("ENVIRONMENT", "test")
os.environ.setdefault(
    "DATABASE_URL",
    os.environ.get(
        "TEST_DATABASE_URL", "postgresql+asyncpg://unmapped:unmapped@localhost:5432/unmapped_test"
    ),
)
os.environ.setdefault("OSRM_URL", "")  # force haversine fallback in tests
os.environ.setdefault("JWT_SECRET", "test-secret-that-is-long-enough-for-hs256")
