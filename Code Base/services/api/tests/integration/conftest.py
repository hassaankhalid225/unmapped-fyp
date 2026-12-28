from __future__ import annotations

import asyncio
import subprocess
import sys

import pytest
from httpx import ASGITransport, AsyncClient


def _db_available() -> bool:
    import asyncpg

    from app.core.config import settings

    async def ping() -> bool:
        try:
            conn = await asyncpg.connect(settings.database_url.replace("+asyncpg", ""), timeout=3)
            await conn.close()
            return True
        except Exception:
            return False

    return asyncio.run(ping())


@pytest.fixture(scope="session", autouse=True)
def database():
    if not _db_available():
        pytest.skip("PostgreSQL not available — run `make up` or set TEST_DATABASE_URL")
    subprocess.run([sys.executable, "-m", "alembic", "downgrade", "base"], check=True, capture_output=True)
    subprocess.run([sys.executable, "-m", "alembic", "upgrade", "head"], check=True, capture_output=True)
    subprocess.run([sys.executable, "-m", "scripts.seed"], check=True, capture_output=True)
    yield


@pytest.fixture
async def client():
    from app.core.rate_limit import limiter
    from app.db.session import engine
    from app.main import app

    limiter.reset()  # one test must not use up the login limit of the next
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c
    await engine.dispose()
