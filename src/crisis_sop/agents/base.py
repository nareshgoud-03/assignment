"""Base agent class with structured JSON parsing and telemetry helpers."""

from __future__ import annotations

import json
import re
from typing import Any, Callable, Dict, Optional

from crisis_sop.models import AgentTraceEvent
from crisis_sop.providers.base import BaseLLMProvider, LLMRequest, LLMResponse


TraceCallback = Callable[[AgentTraceEvent], None]
JSON_FENCE_RE = re.compile(r"```(?:json)?\s*(.*?)\s*```", re.DOTALL | re.IGNORECASE)


def parse_json_payload(raw_text: str) -> Dict[str, Any]:
    """Extract and parse a JSON object from raw LLM output."""
    cleaned = raw_text.strip()
    match = JSON_FENCE_RE.search(cleaned)
    if match:
        cleaned = match.group(1).strip()
    try:
        parsed = json.loads(cleaned)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end > start:
        return json.loads(cleaned[start : end + 1])
    raise ValueError(f"Unable to parse JSON object from agent response: {raw_text[:180]!r}")


class BaseAgent:
    """Shared base class for all SOP pipeline agents."""

    role_name: str = "BaseAgent"

    def __init__(
        self,
        provider: BaseLLMProvider,
        temperature: float = 0.2,
        trace_callback: Optional[TraceCallback] = None,
        timestamp_fn: Optional[Callable[[], str]] = None,
    ) -> None:
        self.provider = provider
        self.temperature = temperature
        self.trace_callback = trace_callback
        self._timestamp_fn = timestamp_fn
        self._step_counter = 0

    def _call_llm(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        stage: str,
        chapter_id: str | None = None,
        revision: int = 0,
        json_mode: bool = False,
        metadata: Dict[str, Any] | None = None,
        summary: str = "",
    ) -> LLMResponse:
        request = LLMRequest(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            agent_role=self.role_name,
            stage=stage,
            chapter_id=chapter_id,
            revision=revision,
            temperature=self.temperature,
            json_mode=json_mode,
            metadata=metadata or {},
        )
        response = self.provider.generate(request)
        self._step_counter += 1
        if self.trace_callback is not None:
            ts = self._timestamp_fn() if self._timestamp_fn else "1970-01-01T00:00:00Z"
            self.trace_callback(
                AgentTraceEvent(
                    step_index=self._step_counter,
                    timestamp_utc=ts,
                    agent_role=self.role_name,
                    stage=stage,
                    chapter_id=chapter_id,
                    revision=revision,
                    provider=response.provider,
                    model=response.model,
                    prompt_hash=response.prompt_hash,
                    latency_ms=response.latency_ms,
                    tokens_in=response.tokens_in,
                    tokens_out=response.tokens_out,
                    status="ok",
                    summary=summary or f"{self.role_name} completed {stage}",
                )
            )
        return response
