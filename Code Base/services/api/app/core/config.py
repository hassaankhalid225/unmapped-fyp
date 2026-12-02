"""Application settings — single source of truth. Values come from env / .env."""

from __future__ import annotations

import json
from functools import lru_cache
from typing import Any, Literal

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # --- App
    app_name: str = "Unmapped API"
    environment: Literal["local", "staging", "production", "test"] = "local"
    debug: bool = False
    api_prefix: str = "/api/v1"
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])
    timezone: str = "Asia/Karachi"
    max_request_body_bytes: int = 1_000_000  # 1 MB; requests above this get 413

    # --- Database / cache
    database_url: str = "postgresql+asyncpg://unmapped:unmapped@localhost:5432/unmapped"
    db_pool_size: int = 10
    redis_url: str = "redis://localhost:6379/0"

    # --- Security & Google OAuth ("Continue with Google")
    jwt_secret: str = "change-me-in-env-local-dev-only-0123456789"
    jwt_algorithm: str = "HS256"
    access_token_ttl_min: int = 15
    refresh_token_ttl_days: int = 30
    password_reset_ttl_min: int = 30
    google_client_ids: list[str] = Field(default_factory=list)
    google_web_client_id: str | None = None
    google_android_client_id: str | None = None
    google_ios_client_id: str | None = None
    hash_salt: str = "change-me-too"  # for hashing social author handles

    # --- Rate limits
    rate_limit_default: str = "60/minute"
    rate_limit_auth: str = "10/minute"
    rate_limit_trip_generate: str = "20/hour"
    rate_limit_public: str = "30/minute"  # unauthenticated lookups by code (share view, group join)
    rate_limit_enabled: bool = True

    # --- Pagination
    page_limit_default: int = 20
    page_limit_max: int = 100

    # --- Domain rules
    checkin_max_distance_m: int = 500
    max_trip_days: int = 10
    default_stability_ratio: float = 0.5
    hazard_route_buffer_m: int = 5000
    family_share_max_hours: int = 72
    platform_commission_pct: int = 10
    max_expense_pkr: int = 5_000_000  # one expense line; guards against typos like an extra 0
    max_expenses_per_trip: int = 500

    # --- Integrations
    osrm_url: str | None = "http://localhost:5000"
    open_meteo_url: str = "https://api.open-meteo.com/v1/forecast"
    weather_cache_ttl_s: int = 3600
    matrix_cache_ttl_s: int = 86400
    google_places_api_key: str | None = None
    http_timeout_s: float = 10.0

    # --- Optional SMTP (for forgot-password emails in production)
    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_user: str | None = None
    smtp_password: str | None = None
    smtp_from_email: str = "noreply@unmapped.pk"

    # --- ML & Monitoring
    ml_artifacts_dir: str = "../../ml/artifacts"
    sentry_dsn: str | None = None

    @field_validator("cors_origins", "google_client_ids", mode="before")
    @classmethod
    def _parse_str_list(cls, v: Any) -> list[str]:
        if v is None or v == "":
            return []
        if isinstance(v, list):
            return [str(x).strip() for x in v if str(x).strip()]
        if isinstance(v, str):
            s = v.strip()
            if s.startswith("["):
                parsed = json.loads(s)
                return [str(x).strip() for x in parsed if str(x).strip()]
            return [item.strip() for item in s.split(",") if item.strip()]
        return list(v)

    @property
    def effective_google_client_ids(self) -> list[str]:
        """Combined list of accepted Google OAuth client IDs (Web + Android + iOS)."""
        ids = list(self.google_client_ids)
        for cid in (self.google_web_client_id, self.google_android_client_id, self.google_ios_client_id):
            if cid and cid.strip() and cid.strip() not in ids:
                ids.append(cid.strip())
        return ids

    @model_validator(mode="after")
    def _check_secrets(self) -> Settings:
        if self.environment in {"staging", "production"}:
            if len(self.jwt_secret) < 32 or self.jwt_secret.startswith("change-me"):
                raise ValueError("JWT_SECRET must be set to 32+ random characters outside local/test")
            if self.hash_salt.startswith("change-me"):
                raise ValueError("HASH_SALT must be set outside local/test")
        return self

    @model_validator(mode="after")
    def _check_cors(self) -> Settings:
        # A wildcard origin together with credentials is unsafe (and rejected by browsers).
        if self.environment in {"staging", "production"} and "*" in self.cors_origins:
            raise ValueError("CORS_ORIGINS must list explicit origins outside local/test")
        return self

    @property
    def is_production(self) -> bool:
        return self.environment == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
