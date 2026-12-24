"""Anthropic Claude Messages API SSE streaming provider."""

from __future__ import annotations

import json
from collections.abc import AsyncIterator

import httpx

from trunk09.errors import ErrorCode, Trunk09Error
from trunk09.llm.protocol import LLMRequest, LLMStreamChunk, LLMUsage, approx_token_count
from trunk09.types import ProviderKind


class AnthropicProvider:
    """SSE streaming adapter for Anthropic Messages API (`/v1/messages`)."""

    def __init__(
        self,
        *,
        api_key: str,
        model: str,
        base_url: str = "https://api.anthropic.com",
        transport: httpx.AsyncBaseTransport | None = None,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self.provider = ProviderKind.ANTHROPIC
        self.model = model
        self._base_url = base_url.rstrip("/")
        self._api_key = api_key
        self._owns_client = client is None
        self._client = client or httpx.AsyncClient(transport=transport)

    async def aclose(self) -> None:
        if self._owns_client:
            await self._client.aclose()

    async def stream_chat(self, request: LLMRequest) -> AsyncIterator[LLMStreamChunk]:
        url = f"{self._base_url}/v1/messages"
        headers = {
            "x-api-key": self._api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
            "Accept": "text/event-stream",
        }
        system_parts: list[str] = []
        messages: list[dict[str, str]] = []
        for msg in request.messages:
            if msg.role == "system":
                system_parts.append(msg.content)
            else:
                messages.append({"role": msg.role, "content": msg.content})

        payload: dict[str, object] = {
            "model": self.model,
            "messages": messages,
            "max_tokens": request.max_tokens,
            "temperature": request.temperature,
            "stream": True,
        }
        if system_parts:
            payload["system"] = "\n\n".join(system_parts)
        if request.stop_sequences:
            payload["stop_sequences"] = list(request.stop_sequences)

        prompt_chars = sum(len(m.content) for m in request.messages)
        completion_chars = 0
        prompt_tokens = 0
        completion_tokens = 0
        cached_tokens = 0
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
                        f"Upstream anthropic returned HTTP {response.status_code}",
                        retryable=True,
                    )
                if response.status_code >= 400:
                    raise Trunk09Error(
                        ErrorCode.LLM_PROVIDER_ERROR,
                        f"Upstream anthropic rejected request (HTTP {response.status_code})",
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
                            "Malformed SSE JSON from anthropic",
                            retryable=False,
                        ) from exc
                    if not isinstance(event, dict):
                        raise Trunk09Error(
                            ErrorCode.LLM_INVALID_RESPONSE,
                            "Unexpected SSE payload type from anthropic",
                            retryable=False,
                        )

                    event_type = event.get("type")
                    if event_type == "message_start":
                        usage = (event.get("message") or {}).get("usage") or {}
                        prompt_tokens = int(usage.get("input_tokens") or 0)
                        cached_tokens = int(usage.get("cache_read_input_tokens") or 0)
                    elif event_type == "content_block_delta":
                        delta = event.get("delta") or {}
                        text = delta.get("text") if delta.get("type") == "text_delta" else None
                        if isinstance(text, str) and text:
                            completion_chars += len(text)
                            yield LLMStreamChunk(
                                delta=text,
                                is_final=False,
                                provider=self.provider,
                                model=self.model,
                            )
                    elif event_type == "message_delta":
                        usage = event.get("usage") or {}
                        if usage.get("output_tokens") is not None:
                            completion_tokens = int(usage["output_tokens"])
        except httpx.TimeoutException as exc:
            raise Trunk09Error(
                ErrorCode.LLM_TIMEOUT,
                "Timeout waiting for anthropic",
                retryable=True,
            ) from exc
        except httpx.HTTPError as exc:
            raise Trunk09Error(
                ErrorCode.LLM_PROVIDER_ERROR,
                "HTTP error calling anthropic",
                retryable=True,
            ) from exc

        final_usage = LLMUsage(
            prompt_tokens=prompt_tokens or approx_token_count("x" * prompt_chars),
            completion_tokens=completion_tokens or approx_token_count("x" * completion_chars),
            cached_prompt_tokens=cached_tokens,
        )
        yield LLMStreamChunk(
            delta="",
            is_final=True,
            usage=final_usage,
            provider=self.provider,
            model=self.model,
            finish_reason="stop",
        )

