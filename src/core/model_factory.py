"""
Model Factory.
Wraps model strings with the appropriate ADK model class.

- Gemini models: passed as plain strings to ADK (native support)
- All other providers: wrapped with LiteLlm for LiteLLM routing

This centralises model instantiation so agents never need to know
whether they're calling OpenAI, Azure, Anthropic, or Gemini.
"""

from __future__ import annotations

import os
from typing import Union

from google.adk.models.lite_llm import LiteLlm

from src.config import get_settings
from src.core.logging import get_logger

logger = get_logger(__name__)


def _configure_provider_env() -> None:
    """
    Set provider-specific environment variables that LiteLLM reads.
    LiteLLM uses env vars for auth, not constructor args.
    """
    settings = get_settings()

    # OpenAI
    if settings.openai_api_key:
        os.environ["OPENAI_API_KEY"] = settings.openai_api_key
    if settings.openai_api_base:
        os.environ["OPENAI_API_BASE"] = settings.openai_api_base
    if settings.openai_organization:
        os.environ["OPENAI_ORGANIZATION"] = settings.openai_organization

    # Azure OpenAI
    if settings.azure_api_key:
        os.environ["AZURE_API_KEY"] = settings.azure_api_key
    if settings.azure_api_base:
        os.environ["AZURE_API_BASE"] = settings.azure_api_base
    if settings.azure_api_version:
        os.environ["AZURE_API_VERSION"] = settings.azure_api_version

    # Anthropic
    if settings.anthropic_api_key:
        os.environ["ANTHROPIC_API_KEY"] = settings.anthropic_api_key

    # Google AI
    if settings.google_api_key:
        os.environ["GOOGLE_API_KEY"] = settings.google_api_key


def make_model(model_string: str) -> Union[str, LiteLlm]:
    """
    Build a model instance appropriate for the given model string.

    Args:
        model_string: Model identifier, e.g.:
            - "openai/gpt-4o"              → LiteLlm-wrapped OpenAI
            - "openai/gpt-4o-mini"         → LiteLlm-wrapped OpenAI
            - "azure/gpt-4o-deployment"    → LiteLlm-wrapped Azure
            - "anthropic/claude-3-5-sonnet-20241022" → LiteLlm-wrapped Claude
            - "gemini-2.0-pro"             → Plain string (ADK native)

    Returns:
        LiteLlm instance for non-Gemini, plain string for Gemini.
    """
    _configure_provider_env()

    # Gemini models: ADK has native support, pass as string
    if model_string.startswith("gemini") or model_string.startswith("models/gemini"):
        logger.debug("using_native_gemini", model=model_string)
        return model_string

    # Everything else: route through LiteLLM
    logger.debug("using_litellm", model=model_string)
    return LiteLlm(model=model_string)


def orchestrator_model() -> Union[str, LiteLlm]:
    """Get the orchestrator model instance."""
    return make_model(get_settings().orchestrator_model)


def agent_model() -> Union[str, LiteLlm]:
    """Get the sub-agent model instance."""
    return make_model(get_settings().agent_model)


def skill_model() -> Union[str, LiteLlm]:
    """Get the skill model instance."""
    return make_model(get_settings().skill_model)
