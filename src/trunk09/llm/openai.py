"""OpenAI and generic OpenAI-Compatible SSE streaming providers (Groq, OpenRouter, Together, Ollama, etc.)."""

from __future__ import annotations

import json
from collections.abc import AsyncIterator

import httpx

from trunk09.errors import ErrorCode, Trunk09Error
from trunk09.llm.protocol import LLMRequest, LLMStreamChunk, LLMUsage, approx_token_count
from trunk09.types import ProviderKind


def _map_finish_reason(raw: str | None) -> str | None:
    if raw in {"stop", "length", "content_filter"}:
        return raw
    return None


class OpenAIProvider:
    """SSE streaming adapter for OpenAI Chat Completions API."""

    def __init__(
        self,
        *,
        api_key: str,
        model: str,
        base_url: str = "https://api.openai.com/v1",
        provider_kind: ProviderKind = ProviderKind.OPENAI,
        transport: httpx.AsyncBaseTransport | None = None,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self.provider = provider_kind
        self.model = model
        self._base_url = base_url.rstrip("/")
        self._api_key = api_key
        self._owns_client = client is None
        self._client = client or httpx.AsyncClient(transport=transport)

    async def aclose(self) -> None:
        if self._owns_client:
            await self._client.aclose()

    async def stream_chat(self, request: LLMRequest) -> AsyncIterator[LLMStreamChunk]:
        url = f"{self._base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
            "Accept": "text/event-stream",
        }
        payload: dict[str, object] = {
            "model": self.model,
            "messages": [{"role": m.role, "content": m.content} for m in request.messages],
            "max_tokens": request.max_tokens,
            "temperature": request.temperature,
            "stream": True,
        }
        if request.stop_sequences:
            payload["stop"] = list(request.stop_sequences)
        if self.provider == ProviderKind.OPENAI:
            payload["stream_options"] = {"include_usage": True}

        prompt_chars = sum(len(m.content) for m in request.messages)
        completion_chars = 0
        saw_usage: LLMUsage | None = None
        emitted_final = False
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
                        f"Upstream {self.provider} returned HTTP {response.status_code}",
                        retryable=True,
                    )
                if response.status_code >= 400:
                    raise Trunk09Error(
                        ErrorCode.LLM_PROVIDER_ERROR,
                        f"Upstream {self.provider} rejected request (HTTP {response.status_code})",
                        retryable=False,
                    )

                async for line in response.aiter_lines():
                    if not line or not line.startswith("data:"):
                        continue
                    data_str = line[5:].strip()
                    if data_str == "[DONE]":
                        break
                    try:
                        event = json.loads(data_str)
                    except json.JSONDecodeError as exc:
                        raise Trunk09Error(
                            ErrorCode.LLM_INVALID_RESPONSE,
                            f"Malformed SSE JSON from {self.provider}",
                            retryable=False,
                        ) from exc
                    if not isinstance(event, dict):
                        raise Trunk09Error(
                            ErrorCode.LLM_INVALID_RESPONSE,
                            f"Unexpected SSE payload type from {self.provider}",
                            retryable=False,
                        )

                    usage_obj = event.get("usage")
                    if isinstance(usage_obj, dict):
                        prompt_details = usage_obj.get("prompt_tokens_details")
                        cached = 0
                        if isinstance(prompt_details, dict):
                            cached = int(prompt_details.get("cached_tokens") or 0)
                        saw_usage = LLMUsage(
                            prompt_tokens=int(usage_obj.get("prompt_tokens") or 0),
                            completion_tokens=int(usage_obj.get("completion_tokens") or 0),
                            cached_prompt_tokens=cached,
                        )

                    choices = event.get("choices") or []
                    if not isinstance(choices, list) or not choices:
                        continue
                    choice = choices[0]
                    delta_obj = choice.get("delta") or {}
                    text = delta_obj.get("content") if isinstance(delta_obj, dict) else None
                    finish_reason = _map_finish_reason(choice.get("finish_reason"))
                    if isinstance(text, str) and text:
                        completion_chars += len(text)
                        yield LLMStreamChunk(
                            delta=text,
                            is_final=finish_reason is not None,
                            usage=saw_usage if finish_reason is not None else None,
                            provider=self.provider,
                            model=self.model,
                            finish_reason=finish_reason,  # type: ignore[arg-type]
                        )
                        if finish_reason is not None:
                            emitted_final = True
                    elif finish_reason is not None:
                        emitted_final = True
                        yield LLMStreamChunk(
                            delta="",
                            is_final=True,
                            usage=saw_usage,
                            provider=self.provider,
                            model=self.model,
                            finish_reason=finish_reason,  # type: ignore[arg-type]
                        )
        except httpx.TimeoutException as exc:
            raise Trunk09Error(
                ErrorCode.LLM_TIMEOUT,
                f"Timeout waiting for {self.provider}",
                retryable=True,
            ) from exc
        except httpx.HTTPError as exc:
            raise Trunk09Error(
                ErrorCode.LLM_PROVIDER_ERROR,
                f"HTTP error calling {self.provider}",
                retryable=True,
            ) from exc

        if not emitted_final:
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


class OpenAICompatProvider(OpenAIProvider):
    """Generic OpenAI-compatible SSE adapter (Groq, OpenRouter, Together, DeepSeek, Ollama)."""

    def __init__(
        self,
        *,
        api_key: str,
        model: str,
        base_url: str,
        transport: httpx.AsyncBaseTransport | None = None,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        super().__init__(
            api_key=api_key,
            model=model,
            base_url=base_url,
            provider_kind=ProviderKind.OPENAI_COMPATIBLE,
            transport=transport,
            client=client,
        )
