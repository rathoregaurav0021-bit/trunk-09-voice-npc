"""Google Gemini streamGenerateContent SSE streaming provider."""

from __future__ import annotations

import json
from collections.abc import AsyncIterator

import httpx

from trunk09.errors import ErrorCode, Trunk09Error
from trunk09.llm.protocol import LLMRequest, LLMStreamChunk, LLMUsage, approx_token_count
from trunk09.types import ProviderKind


class GeminiProvider:
    """SSE streaming adapter for Google Gemini REST API (`streamGenerateContent?alt=sse`)."""

    def __init__(
        self,
        *,
        api_key: str,
        model: str,
        base_url: str = "https://generativelanguage.googleapis.com/v1beta",
        transport: httpx.AsyncBaseTransport | None = None,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self.provider = ProviderKind.GOOGLE_GEMINI
        self.model = model
        self._base_url = base_url.rstrip("/")
        self._api_key = api_key
        self._owns_client = client is None
        self._client = client or httpx.AsyncClient(transport=transport)

    async def aclose(self) -> None:
        if self._owns_client:
            await self._client.aclose()

    async def stream_chat(self, request: LLMRequest) -> AsyncIterator[LLMStreamChunk]:
        url = f"{self._base_url}/models/{self.model}:streamGenerateContent?alt=sse"
        headers = {
            "x-goog-api-key": self._api_key,
            "Content-Type": "application/json",
            "Accept": "text/event-stream",
        }
        system_parts: list[str] = []
        contents: list[dict[str, object]] = []
        for msg in request.messages:
            if msg.role == "system":
                system_parts.append(msg.content)
            else:
                role = "model" if msg.role == "assistant" else "user"
                contents.append({"role": role, "parts": [{"text": msg.content}]})

        payload: dict[str, object] = {
            "contents": contents,
            "generationConfig": {
                "maxOutputTokens": request.max_tokens,
                "temperature": request.temperature,
            },
        }
        if system_parts:
            payload["system_instruction"] = {"parts": [{"text": "\n\n".join(system_parts)}]}
        if request.stop_sequences:
            payload["generationConfig"]["stopSequences"] = list(request.stop_sequences)  # type: ignore[index]

        prompt_chars = sum(len(m.content) for m in request.messages)
        completion_chars = 0
        saw_usage: LLMUsage | None = None
        timeout = httpx.Timeout(
            connect=request.ttft_timeout_ms / 1000.0,
            read=request.ttft_timeout_ms / 1000.0,
            write=5.0,
            pool=5.0,
        )

        try:
            async with self._client.stream(
                "POST", url, headers=headers, json=payload, timeout=timeout
            ) as response:
                if response.status_code in {429, 500, 502, 503, 504}:
                    raise Trunk09Error(
                        ErrorCode.LLM_PROVIDER_ERROR,
                        f"Upstream google_gemini returned HTTP {response.status_code}",
                        retryable=True,
                    )
                if response.status_code >= 400:
                    raise Trunk09Error(
                        ErrorCode.LLM_PROVIDER_ERROR,
                        f"Upstream google_gemini rejected request (HTTP {response.status_code})",
                        retryable=False,
                    )

                async for line in response.aiter_lines():
                    if not line or not line.startswith("data:"):
                        continue
                    data_str = line[5:].strip()
                    if not data_str:
                        continue
                    try:
                        event = json.loads(data_str)
                    except json.JSONDecodeError as exc:
                        raise Trunk09Error(
                            ErrorCode.LLM_INVALID_RESPONSE,
                            "Malformed SSE JSON from google_gemini",
                            retryable=False,
                        ) from exc
                    if not isinstance(event, dict):
                        raise Trunk09Error(
                            ErrorCode.LLM_INVALID_RESPONSE,
                            "Unexpected SSE payload type from google_gemini",
                            retryable=False,
                        )

                    usage_meta = event.get("usageMetadata")
                    if isinstance(usage_meta, dict):
                        saw_usage = LLMUsage(
                            prompt_tokens=int(usage_meta.get("promptTokenCount") or 0),
                            completion_tokens=int(usage_meta.get("candidatesTokenCount") or 0),
                            cached_prompt_tokens=int(usage_meta.get("cachedContentTokenCount") or 0),
                        )

                    candidates = event.get("candidates") or []
                    if not isinstance(candidates, list) or not candidates:
                        continue
                    parts = ((candidates[0].get("content") or {}).get("parts")) or []
                    for part in parts:
                        text = part.get("text") if isinstance(part, dict) else None
                        if isinstance(text, str) and text:
                            completion_chars += len(text)
                            yield LLMStreamChunk(
                                delta=text,
                                is_final=False,
                                provider=self.provider,
                                model=self.model,
                            )
        except httpx.TimeoutException as exc:
            raise Trunk09Error(
                ErrorCode.LLM_TIMEOUT,
                "Timeout waiting for google_gemini",
                retryable=True,
            ) from exc
        except httpx.HTTPError as exc:
            raise Trunk09Error(
                ErrorCode.LLM_PROVIDER_ERROR,
                "HTTP error calling google_gemini",
                retryable=True,
            ) from exc

        final_usage = saw_usage or LLMUsage(
            prompt_tokens=approx_token_count("x" * prompt_chars),
            completion_tokens=approx_token_count("x" * completion_chars),
        )
        yield LLMStreamChunk(
            delta="",
            is_final=True,
            usage=final_usage,
            provider=self.provider,
            model=self.model,
            finish_reason="stop",
        )

