"""
Application configuration loaded from environment variables.
Uses pydantic-settings for type-safe config with .env support.
"""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # ── Database ──────────────────────────────────────────────
    DATABASE_URL: str = "mysql+pymysql://root:password@localhost:3306/finance_dashboard"

    # ── JWT / Auth ────────────────────────────────────────────
    SECRET_KEY: str = "change-me-to-a-random-64-char-secret-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # ── App ───────────────────────────────────────────────────
    APP_NAME: str = "Finance Dashboard API"
    APP_ENV: str = "development"
    DEBUG: bool = True

    # ── Rate Limiting ─────────────────────────────────────────
    RATE_LIMIT_PER_MINUTE: int = 60


@lru_cache
def get_settings() -> Settings:
    return Settings()
