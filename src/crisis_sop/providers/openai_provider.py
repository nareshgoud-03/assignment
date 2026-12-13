"""OpenAI and OpenAI-compatible HTTP LLM provider."""

from __future__ import annotations

import os
import time
from typing import Any, Dict

import requests

from crisis_sop.providers.base import BaseLLMProvider, LLMRequest, LLMResponse


class OpenAICompatibleProvider(BaseLLMProvider):
    """Calls /v1/chat/completions on OpenAI, Ollama, vLLM, or compatible gateways."""

    provider_name = "openai"

    def __init__(
        self,
        model_name: str = "gpt-4o-mini",
        api_key: str | None = None,
        base_url: str | None = None,
        timeout_seconds: int = 60,
        max_retries: int = 2,
    ) -> None:
        super().__init__(model_name=model_name)
        self.api_key = api_key if api_key is not None else os.getenv("OPENAI_API_KEY", "")
        self.base_url = (
            base_url or os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
        ).rstrip("/")
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries

    def generate(self, request: LLMRequest) -> LLMResponse:
        is_local = "localhost" in self.base_url or "127.0.0.1" in self.base_url
        if (not self.api_key or self.api_key in ("your-key-here", "your-api-key")) and not is_local:
            raise RuntimeError(
                "OPENAI_API_KEY is missing or still set to a placeholder value. "
                "Provide a real OPENAI_API_KEY in your environment, or run with "
                "`--provider mock` for credential-free deterministic execution."
            )

        url = f"{self.base_url}/chat/completions"
        headers: Dict[str, str] = {"Content-Type": "application/json"}
        if self.api_key and not is_local:
            headers["Authorization"] = f"Bearer {self.api_key}"

        payload: Dict[str, Any] = {
            "model": self.model_name,
            "temperature": request.temperature,
            "messages": [
                {"role": "system", "content": request.system_prompt},
                {"role": "user", "content": request.user_prompt},
            ],
        }
        if request.json_mode:
            payload["response_format"] = {"type": "json_object"}

        last_err: Exception | None = None
        for attempt in range(self.max_retries + 1):
            t0 = time.perf_counter()
            try:
                resp = requests.post(
                    url,
                    headers=headers,
                    json=payload,
                    timeout=self.timeout_seconds,
                )
                if resp.status_code in (429, 500, 502, 503, 504) and attempt < self.max_retries:
                    time.sleep(1.5 * (attempt + 1))
                    continue
                if resp.status_code >= 400:
                    raise RuntimeError(
                        f"OpenAI-compatible API HTTP {resp.status_code}: {resp.text.strip()[:400]}"
                    )
                data = resp.json()
                latency_ms = max(1, int((time.perf_counter() - t0) * 1000))
                content = data["choices"][0]["message"]["content"]
                usage = data.get("usage", {})
                return LLMResponse(
                    content=content,
                    provider=self.provider_name,
                    model=data.get("model", self.model_name),
                    prompt_hash=request.prompt_hash(),
                    latency_ms=latency_ms,
                    tokens_in=int(usage.get("prompt_tokens", max(1, len(request.user_prompt) // 4))),
                    tokens_out=int(usage.get("completion_tokens", max(1, len(content) // 4))),
                )
            except requests.RequestException as exc:
                last_err = exc
                if attempt < self.max_retries:
                    time.sleep(1.5 * (attempt + 1))
                    continue
                raise RuntimeError(f"OpenAI-compatible request failed: {exc}") from exc

        raise RuntimeError(f"OpenAI-compatible request failed after retries: {last_err}")
