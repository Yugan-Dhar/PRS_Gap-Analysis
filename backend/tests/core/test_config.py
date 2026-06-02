from pathlib import Path

from app.core.config import (
    AppEnvironment,
    EmbeddingProvider,
    Settings,
    clear_settings_cache,
    get_settings,
)


def test_settings_defaults_are_loaded() -> None:
    clear_settings_cache()

    settings = Settings(_env_file=None)

    assert settings.app_env is AppEnvironment.DEVELOPMENT
    assert settings.data_dir == Path("backend/data")
    assert settings.upload_dir == Path("backend/data/uploads")
    assert settings.standards_dir == Path("backend/data/standards")
    assert settings.embeddings_dir == Path("backend/data/embeddings")
    assert settings.embedding_provider is EmbeddingProvider.SENTENCE_TRANSFORMER
    assert settings.embedding_model == "sentence-transformers/all-MiniLM-L6-v2"
    assert settings.embedding_dim == 384
    assert settings.embedding_batch_size == 32
    assert settings.embedding_normalize is True
    assert settings.log_level == "INFO"


def test_settings_respect_environment_overrides(monkeypatch) -> None:
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("DATA_DIR", "custom/data")
    monkeypatch.setenv("UPLOAD_DIR", "custom/uploads")
    monkeypatch.setenv("STANDARDS_DIR", "custom/standards")
    monkeypatch.setenv("EMBEDDING_MODEL", "mock-model")
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")
    clear_settings_cache()

    settings = get_settings()

    assert settings.app_env is AppEnvironment.TEST
    assert settings.data_dir == Path("custom/data")
    assert settings.upload_dir == Path("custom/uploads")
    assert settings.standards_dir == Path("custom/standards")
    assert settings.embedding_model == "mock-model"
    assert settings.log_level == "DEBUG"
    assert settings.is_test is True
