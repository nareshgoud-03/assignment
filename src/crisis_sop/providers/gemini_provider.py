"""Google Gemini REST API LLM provider."""

from __future__ import annotations

import os
import time
from typing import Any, Dict

import requests

from crisis_sop.providers.base import BaseLLMProvider, LLMRequest, LLMResponse


class GeminiProvider(BaseLLMProvider):
    """Calls Gemini generateContent REST API using GEMINI_API_KEY."""

    provider_name = "gemini"

    def __init__(
        self,
        model_name: str = "gemini-2.5-flash",
        api_key: str | None = None,
        timeout_seconds: int = 60,
        max_retries: int = 2,
    ) -> None:
        super().__init__(model_name=model_name)
        self.api_key = api_key if api_key is not None else os.getenv("GEMINI_API_KEY", "")
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries

    def generate(self, request: LLMRequest) -> LLMResponse:
        if not self.api_key or self.api_key in ("your-key-here", "your-gemini-key"):
            raise RuntimeError(
                "GEMINI_API_KEY is missing or still set to a placeholder value. "
                "Provide a real GEMINI_API_KEY in your environment, or run with "
                "`--provider mock` for credential-free deterministic execution."
            )

        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.model_name}:generateContent"
        )
        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": self.api_key,
        }
        generation_config: Dict[str, Any] = {"temperature": request.temperature}
        if request.json_mode:
            generation_config["responseMimeType"] = "application/json"

        payload: Dict[str, Any] = {
            "system_instruction": {"parts": [{"text": request.system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": request.user_prompt}]}],
            "generationConfig": generation_config,
        }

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
                        f"Gemini API HTTP {resp.status_code}: {resp.text.strip()[:400]}"
                    )
                data = resp.json()
                latency_ms = max(1, int((time.perf_counter() - t0) * 1000))
                candidates = data.get("candidates", [])
                parts = candidates[0]["content"]["parts"] if candidates else []
                content = "".join(p.get("text", "") for p in parts)
                usage = data.get("usageMetadata", {})
                return LLMResponse(
                    content=content,
                    provider=self.provider_name,
                    model=self.model_name,
                    prompt_hash=request.prompt_hash(),
                    latency_ms=latency_ms,
                    tokens_in=int(usage.get("promptTokenCount", max(1, len(request.user_prompt) // 4))),
                    tokens_out=int(usage.get("candidatesTokenCount", max(1, len(content) // 4))),
                )
            except requests.RequestException as exc:
                last_err = exc
                if attempt < self.max_retries:
                    time.sleep(1.5 * (attempt + 1))
                    continue
                raise RuntimeError(f"Gemini request failed: {exc}") from exc

        raise RuntimeError(f"Gemini request failed after retries: {last_err}")
