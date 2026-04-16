"""
Configuration management using pydantic-settings.

Supports multiple LLM providers via LiteLLM:
- OpenAI (openai/gpt-4o, openai/gpt-4o-mini)
- Azure OpenAI (azure/deployment-name)
- Anthropic (anthropic/claude-3-5-sonnet-20241022)
- Google Gemini (direct string e.g. gemini-2.0-pro)
"""

from __future__ import annotations

from enum import Enum
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Environment(str, Enum):
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"


class SessionBackend(str, Enum):
    MEMORY = "memory"
    REDIS = "redis"
    POSTGRESQL = "postgresql"


class ModelProvider(str, Enum):
    OPENAI = "openai"
    AZURE = "azure"
    ANTHROPIC = "anthropic"
    GEMINI = "gemini"


class Settings(BaseSettings):
    """Application settings loaded from environment."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── App ──────────────────────────────────────────────────
    app_name: str = "trip_planner"
    app_env: Environment = Environment.DEVELOPMENT
    app_port: int = 8080

    # ── LLM Provider ─────────────────────────────────────────
    model_provider: ModelProvider = ModelProvider.OPENAI

    # ── OpenAI ───────────────────────────────────────────────
    openai_api_key: str = ""
    openai_api_base: str = ""  # Optional: for OpenAI-compatible endpoints
    openai_organization: str = ""

    # ── Azure OpenAI (optional alternative) ──────────────────
    azure_api_key: str = ""
    azure_api_base: str = ""
    azure_api_version: str = "2024-02-15-preview"

    # ── Anthropic (optional alternative) ─────────────────────
    anthropic_api_key: str = ""

    # ── Google AI (optional alternative) ─────────────────────
    google_api_key: str = ""

    # ── Model Names (LiteLLM format) ─────────────────────────
    # Default to OpenAI — override via env vars
    # Format examples:
    #   OpenAI:     openai/gpt-4o, openai/gpt-4o-mini
    #   Azure:      azure/your-deployment-name
    #   Anthropic:  anthropic/claude-3-5-sonnet-20241022
    #   Gemini:     gemini-2.0-pro (direct, no prefix)
    orchestrator_model: str = "openai/gpt-4o"
    agent_model: str = "openai/gpt-4o-mini"
    skill_model: str = "openai/gpt-4o-mini"

    # ── MCP Server Ports ─────────────────────────────────────
    mcp_flight_server_port: int = 3001
    mcp_hotel_server_port: int = 3002
    mcp_weather_server_port: int = 3003
    mcp_currency_server_port: int = 3004

# ── External APIs ────────────────────────────────────────
    # Duffel (replaces Amadeus as of 2026)
    duffel_access_token: str = ""

    hotel_api_key: str = ""
    hotel_api_host: str = "booking-com.p.rapidapi.com"

    openweather_api_key: str = ""
    currency_api_url: str = "https://api.frankfurter.app"
    google_maps_api_key: str = ""

    # ── Session ──────────────────────────────────────────────
    session_backend: SessionBackend = SessionBackend.MEMORY
    redis_url: str = "redis://localhost:6379/0"
    database_url: str = ""

    # ── Observability ────────────────────────────────────────
    log_level: str = "INFO"
    enable_tracing: bool = True
    otel_exporter_endpoint: str = "http://localhost:4317"

    # ── A2A ──────────────────────────────────────────────────
    a2a_enabled: bool = False
    a2a_booking_agent_url: str = "http://localhost:8001/a2a/booking_agent"
    a2a_experience_agent_url: str = "http://localhost:8002/a2a/experience_agent"

    @property
    def is_production(self) -> bool:
        return self.app_env == Environment.PRODUCTION

    @property
    def mcp_flight_url(self) -> str:
        return f"http://localhost:{self.mcp_flight_server_port}/mcp"

    @property
    def mcp_hotel_url(self) -> str:
        return f"http://localhost:{self.mcp_hotel_server_port}/mcp"

    @property
    def mcp_weather_url(self) -> str:
        return f"http://localhost:{self.mcp_weather_server_port}/mcp"

    @property
    def mcp_currency_url(self) -> str:
        return f"http://localhost:{self.mcp_currency_server_port}/mcp"


@lru_cache
def get_settings() -> Settings:
    """Cached singleton settings instance."""
    return Settings()
