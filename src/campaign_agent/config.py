"""Application settings, read from environment variables and an optional `.env` file."""

from functools import lru_cache
from typing import Literal

from pydantic import PostgresDsn, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # env_ignore_empty: `ANTHROPIC_API_KEY=` in .env means "not set", not an empty-string key.
    model_config = SettingsConfigDict(env_file=".env", env_ignore_empty=True, extra="ignore")

    database_url: PostgresDsn
    # Optional until the first real agent (step 6): tests mock the LLM and never need a key.
    anthropic_api_key: SecretStr | None = None
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"


@lru_cache
def get_settings() -> Settings:
    """Load settings once per process, so every caller sees the same values."""
    return Settings()
