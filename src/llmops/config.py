"""Application configuration via pydantic-settings.

Settings are read from environment variables (optionally prefixed with
``LLMOPS_``) and from a local ``.env`` file. See ``.env.example`` for the full
list of supported variables.
"""

from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for the llmops-platform service."""

    model_config = SettingsConfigDict(
        env_prefix="LLMOPS_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Service metadata
    app_name: str = Field(default="llmops-platform", description="Service name.")
    environment: str = Field(default="development", description="Deployment environment.")
    log_level: str = Field(default="INFO", description="Root logging level.")

    # HTTP server
    host: str = Field(default="0.0.0.0", description="Bind address.")
    port: int = Field(default=8000, description="Bind port.")

    # LLM provider configuration (external calls are stubbed in this scaffold)
    llm_provider: str = Field(default="openai", description="Default LLM provider id.")
    llm_api_base: str = Field(
        default="https://api.openai.com/v1",
        description="Base URL for the LLM provider API.",
    )
    llm_api_key: str = Field(default="", description="API key for the LLM provider.")
    llm_request_timeout_seconds: float = Field(
        default=30.0, description="Per-request timeout for outbound LLM calls."
    )

    # Persistence for prompt and artifact storage
    prompt_store_bucket: str = Field(
        default="llmops-prompt-store",
        description="Object-store bucket for prompt versions and artifacts.",
    )

    @property
    def is_production(self) -> bool:
        """Return ``True`` when running in a production environment."""
        return self.environment.lower() in {"prod", "production"}


@lru_cache
def get_settings() -> Settings:
    """Return a cached :class:`Settings` instance."""
    return Settings()
