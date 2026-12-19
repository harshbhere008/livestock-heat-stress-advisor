"""Backend environment configuration (no hardcoded secrets)."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    """Application settings loaded from environment variables."""

    app_name: str = "Livestock Heat Stress Advisory API"
    app_version: str = "2.0.0"
    environment: str = os.getenv("ENVIRONMENT", "development")
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./livestock_v2.db")
    cors_origins: tuple[str, ...] = tuple(
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS", "http://localhost:5173,http://localhost:4173,http://localhost:3000"
        ).split(",")
        if origin.strip()
    )
    rate_limit_per_min: int = int(os.getenv("API_RATE_LIMIT_PER_MIN", "120"))
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "").strip()


settings = Settings()
