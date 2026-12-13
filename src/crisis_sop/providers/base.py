"""Base classes for pluggable LLM providers."""

from __future__ import annotations

import hashlib
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict


@dataclass
class LLMRequest:
    """Normalized prompt payload sent to an LLM provider."""

    system_prompt: str
    user_prompt: str
    agent_role: str
    stage: str
    chapter_id: str | None = None
    revision: int = 0
    temperature: float = 0.2
    json_mode: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)

    def prompt_hash(self) -> str:
        payload = f"{self.agent_role}|{self.stage}|{self.chapter_id}|{self.system_prompt}|{self.user_prompt}"
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


@dataclass
class LLMResponse:
    """Normalized completion payload returned by an LLM provider."""

    content: str
    provider: str
    model: str
    prompt_hash: str
    latency_ms: int
    tokens_in: int
    tokens_out: int


class BaseLLMProvider(ABC):
    """Abstract interface implemented by mock and live LLM providers."""

    provider_name: str = "base"

    def __init__(self, model_name: str) -> None:
        self.model_name = model_name

    @abstractmethod
    def generate(self, request: LLMRequest) -> LLMResponse:
        """Execute a completion request and return structured telemetry."""
