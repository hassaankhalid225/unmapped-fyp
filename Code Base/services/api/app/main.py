"""FastAPI application factory."""

from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from slowapi.middleware import SlowAPIMiddleware
from sqlalchemy import text

from app.api.router import api_router
from app.core.cache import get_redis
from app.core.config import settings
from app.core.errors import register_error_handlers
from app.core.logging import RequestIdMiddleware, configure_logging, logger
from app.core.middleware import BodySizeLimitMiddleware, SecurityHeadersMiddleware
from app.core.rate_limit import limiter
from app.db.session import engine
from app.integrations.http import close_http_client

READINESS_TIMEOUT_S = 3.0


def _init_sentry() -> None:
    """Optional crash reporting (NFR-OBS-01). No-op unless SENTRY_DSN is set and sentry-sdk installed."""
    if not settings.sentry_dsn:
        return
    try:
        import sentry_sdk
    except ImportError:
        logger.warning("sentry_sdk_missing")
        return
    sentry_sdk.init(dsn=settings.sentry_dsn, environment=settings.environment, send_default_pii=False)


@asynccontextmanager
async def lifespan(_: FastAPI):
    configure_logging()
    _init_sentry()
    logger.info("startup", env=settings.environment)
    yield
    await close_http_client()
    await engine.dispose()


async def _check_db() -> str:
    try:
        async with asyncio.timeout(READINESS_TIMEOUT_S), engine.connect() as c:
            await c.execute(text("SELECT 1"))
        return "ok"
    except Exception as e:
        return f"error: {e.__class__.__name__}"


async def _check_redis() -> str:
    try:
        async with asyncio.timeout(READINESS_TIMEOUT_S):
            await get_redis().ping()
        return "ok"
    except Exception as e:
        return f"error: {e.__class__.__name__}"


def create_app() -> FastAPI:
    docs_enabled = not settings.is_production
    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        lifespan=lifespan,
        docs_url="/docs" if docs_enabled else None,
        redoc_url="/redoc" if docs_enabled else None,
        openapi_url="/openapi.json" if docs_enabled else None,
    )
    app.state.limiter = limiter
    register_error_handlers(app)

    # Order: the last middleware added is the outermost.
    app.add_middleware(SlowAPIMiddleware)
    app.add_middleware(GZipMiddleware, minimum_size=1000)
    app.add_middleware(BodySizeLimitMiddleware, max_bytes=settings.max_request_body_bytes)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "Idempotency-Key", "X-Request-ID"],
        expose_headers=["X-Request-ID", "Retry-After"],
        max_age=600,
    )
    app.add_middleware(SecurityHeadersMiddleware, hsts=settings.environment in {"staging", "production"})
    app.add_middleware(RequestIdMiddleware)

    @app.get("/health", tags=["system"])
    @limiter.exempt
    async def health() -> dict:
        """Liveness: the process is up. Never touches dependencies."""
        return {"status": "ok"}

    @app.get("/ready", tags=["system"])
    @limiter.exempt
    async def ready() -> JSONResponse:
        """Readiness: PostGIS + Redis reachable. 503 when any dependency is down."""
        checks = {"db": await _check_db(), "redis": await _check_redis()}
        ok = all(v == "ok" for v in checks.values())
        return JSONResponse({"status": "ok" if ok else "degraded", **checks}, status_code=200 if ok else 503)

    app.include_router(api_router, prefix=settings.api_prefix)
    return app


app = create_app()
