"""Application settings — single source of truth. Values come from env / .env."""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field, model_validator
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

    # --- Database / cache
    database_url: str = "postgresql+asyncpg://unmapped:unmapped@localhost:5432/unmapped"
    db_pool_size: int = 10
    redis_url: str = "redis://localhost:6379/0"

    # --- Security
    jwt_secret: str = "change-me-in-env-local-dev-only-0123456789"
    jwt_algorithm: str = "HS256"
    access_token_ttl_min: int = 15
    refresh_token_ttl_days: int = 30
    google_client_ids: list[str] = Field(default_factory=list)
    hash_salt: str = "change-me-too"  # for hashing social author handles

    # --- Rate limits
    rate_limit_default: str = "60/minute"
    rate_limit_auth: str = "10/minute"
    rate_limit_trip_generate: str = "20/hour"

    # --- Domain rules
    checkin_max_distance_m: int = 500
    max_trip_days: int = 10
    default_stability_ratio: float = 0.5
    hazard_route_buffer_m: int = 5000

    # --- Integrations
    osrm_url: str | None = "http://localhost:5000"
    open_meteo_url: str = "https://api.open-meteo.com/v1/forecast"
    weather_cache_ttl_s: int = 3600
    matrix_cache_ttl_s: int = 86400
    google_places_api_key: str | None = None
    http_timeout_s: float = 10.0

    # --- ML
    ml_artifacts_dir: str = "../../ml/artifacts"
    sentry_dsn: str | None = None

    @model_validator(mode="after")
    def _check_secrets(self) -> Settings:
        if self.environment in {"staging", "production"}:
            if len(self.jwt_secret) < 32 or self.jwt_secret.startswith("change-me"):
                raise ValueError("JWT_SECRET must be set to 32+ random characters outside local/test")
            if self.hash_salt.startswith("change-me"):
                raise ValueError("HASH_SALT must be set outside local/test")
        return self

    @property
    def is_production(self) -> bool:
        return self.environment == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
