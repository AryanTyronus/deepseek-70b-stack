"""Application configuration loaded from environment variables."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Load variables from backend/.env before Settings is instantiated.
ENV_PATH = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(ENV_PATH)


class Settings(BaseSettings):
    """Runtime configuration for the backend service."""

    model_config = SettingsConfigDict(
        env_file=str(ENV_PATH),
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    app_name: str = "JARVIS Backend"
    app_version: str = "1.0.0"
    debug: bool = False

    api_prefix: str = ""
    cors_origins: list[str] = Field(default_factory=lambda: ["*"])

    llm_base_url: str = "http://localhost:8001/v1"
    llm_api_key: str = "EMPTY"
    llm_model: str = "deepseek-ai/deepseek-llm-67b-chat"
    llm_timeout_seconds: float = 120.0
    llm_max_tokens: int = 512
    llm_temperature: float = 0.7

    memory_enabled: bool = True
    memory_history_limit: int = 12
    memory_retrieval_limit: int = 4

    rag_enabled: bool = False
    rag_top_k: int = 4
    rag_embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    rag_bootstrap_file: str | None = None

    auth_enabled: bool = False
    jwt_secret: str = "change-me"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: str | list[str]) -> list[str]:
        """Allow CORS origins to be supplied as CSV or JSON-like list."""
        if isinstance(value, str):
            value = value.strip()
            if not value:
                return ["*"]
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value

    @field_validator("api_prefix")
    @classmethod
    def normalize_api_prefix(cls, value: str) -> str:
        """Normalize prefix to empty or `/segment` form."""
        value = value.strip()
        if value in {"", "/"}:
            return ""
        return value if value.startswith("/") else f"/{value}"


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance."""
    return Settings()
