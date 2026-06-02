"""Application configuration."""

from enum import StrEnum
from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppEnvironment(StrEnum):
    """Supported runtime environments."""

    DEVELOPMENT = "development"
    TEST = "test"
    PRODUCTION = "production"


class EmbeddingProvider(StrEnum):
    """Supported embedding backends."""

    SENTENCE_TRANSFORMER = "sentence_transformer"
    OPENAI = "openai"
    HASH = "hash"


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    app_name: str = "PRS Backend"
    app_env: AppEnvironment = AppEnvironment.DEVELOPMENT
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    data_dir: Path = Field(default=Path("backend/data"))
    upload_dir: Path = Field(default=Path("backend/data/uploads"))
    standards_dir: Path = Field(default=Path("backend/data/standards"))
    extracted_dir: Path = Field(default=Path("backend/data/extracted"))
    chunks_dir: Path = Field(default=Path("backend/data/chunks"))
    reports_dir: Path = Field(default=Path("backend/data/reports"))
    embeddings_dir: Path = Field(default=Path("backend/data/embeddings"))
    embedding_provider: EmbeddingProvider = EmbeddingProvider.SENTENCE_TRANSFORMER
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_dim: int = 384
    embedding_batch_size: int = Field(default=32, ge=1, le=512)
    embedding_normalize: bool = True
    embedding_cache_path: Path = Field(
        default=Path("backend/data/embeddings/_cache/embeddings.jsonl")
    )
    log_level: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    @property
    def is_development(self) -> bool:
        return self.app_env is AppEnvironment.DEVELOPMENT

    @property
    def is_test(self) -> bool:
        return self.app_env is AppEnvironment.TEST

    @property
    def is_production(self) -> bool:
        return self.app_env is AppEnvironment.PRODUCTION


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached application settings."""

    return Settings()


def clear_settings_cache() -> None:
    """Clear cached settings for tests and local reloads."""

    get_settings.cache_clear()


settings = get_settings()
