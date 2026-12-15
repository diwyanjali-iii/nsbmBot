"""Application settings driven by environment variables."""

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Centralized configuration for all NSBM Bot services."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: Literal["dev", "prod", "test"] = "dev"
    log_level: str = "INFO"

    # LLM / OpenRouter
    openrouter_api_key: str = ""
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    llm_model: str = "openai/gpt-4o-mini"
    llm_timeout_s: float = 20.0
    llm_max_retries: int = 2
    llm_mode: Literal["replay", "live", "record"] = "replay"

    # Embeddings
    embed_model: str = "BAAI/bge-small-en-v1.5"
    embed_dim: int = 384

    # Qdrant
    qdrant_url: str = "http://qdrant:6333"
    qdrant_collection: str = "nsbm_kb"
    retrieval_top_k: int = 6
    retrieval_score_threshold: float = 0.35

    # Guardrails
    topic_gate_threshold: float = 0.75

    # Auth & Rate Limiting
    admin_api_key: str = "change-me-admin-key"
    internal_api_key: str = "change-me-internal-key"
    rate_limit_per_min: int = 20

    # Voice services
    stt_url: str = "http://stt:8100"
    stt_model: str = "small"
    max_audio_seconds: int = 60
    max_audio_bytes: int = 10 * 1024 * 1024
    tts_url: str = "http://tts:8200"
    tts_voice: str = "en_US-amy-medium"

    # Session memory
    session_ttl_seconds: int = 1800
    session_max_turns: int = 6
    session_token_budget: int = 1200


@lru_cache
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()
