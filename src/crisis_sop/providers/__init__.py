"""LLM provider abstraction and factory."""

from __future__ import annotations

from crisis_sop.config import PipelineConfig
from crisis_sop.providers.base import BaseLLMProvider, LLMRequest, LLMResponse
from crisis_sop.providers.gemini_provider import GeminiProvider
from crisis_sop.providers.mock_provider import DeterministicMockProvider
from crisis_sop.providers.openai_provider import OpenAICompatibleProvider


def create_provider(config: PipelineConfig) -> BaseLLMProvider:
    """Instantiate the configured LLM provider."""
    name = config.provider.strip().lower()
    if name == "mock":
        return DeterministicMockProvider(model_name=config.resolved_model())
    if name == "openai":
        return OpenAICompatibleProvider(
            model_name=config.resolved_model(),
            timeout_seconds=config.timeout_seconds,
        )
    if name == "gemini":
        return GeminiProvider(
            model_name=config.resolved_model(),
            timeout_seconds=config.timeout_seconds,
        )
    raise ValueError(
        f"Unsupported LLM provider {config.provider!r}. Choose from: mock, openai, gemini."
    )


__all__ = [
    "BaseLLMProvider",
    "DeterministicMockProvider",
    "GeminiProvider",
    "LLMRequest",
    "LLMResponse",
    "OpenAICompatibleProvider",
    "create_provider",
]
