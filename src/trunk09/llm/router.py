"""Multi-LLM failover router with pre-first-delta retry and zero mid-stream token splicing."""

from __future__ import annotations

from collections.abc import AsyncIterator, Sequence

from trunk09.config import AppSettings
from trunk09.errors import ErrorCode, Trunk09Error
from trunk09.llm.anthropic import AnthropicProvider
from trunk09.llm.gemini import GeminiProvider
from trunk09.llm.openai import OpenAICompatProvider, OpenAIProvider
from trunk09.llm.protocol import LLMProvider, LLMRequest, LLMStreamChunk
from trunk09.telemetry import log_event
from trunk09.types import ProviderKind


class LLMRouter:
    """Streams from primary provider and fails over cleanly ONLY before first yielded delta."""

    def __init__(self, providers: Sequence[LLMProvider], *, max_retries: int = 1) -> None:
        if not providers:
            raise ValueError("LLMRouter requires at least one configured LLMProvider")
        self._providers = tuple(providers)
        self._max_retries = max(0, max_retries)
        self._failover_total = 0

    @property
    def primary(self) -> LLMProvider:
        return self._providers[0]

    @property
    def failover_total(self) -> int:
        return self._failover_total

    async def aclose(self) -> None:
        for provider in self._providers:
            await provider.aclose()

    async def stream_with_fallback(self, request: LLMRequest) -> AsyncIterator[LLMStreamChunk]:
        last_error: Trunk09Error | None = None
        for idx, provider in enumerate(self._providers):
            attempts = self._max_retries + 1 if idx == 0 else 1
            for attempt in range(attempts):
                if idx > 0 and attempt == 0:
                    self._failover_total += 1
                    log_event(
                        "llm_failover",
                        level="WARNING",
                        provider=provider.provider.value,
                        model=provider.model,
                        error_code=last_error.code.value if last_error is not None else None,
                    )
                emitted_any = False
                try:
                    async for chunk in provider.stream_chat(request):
                        if chunk.delta:
                            emitted_any = True
                        yield chunk
                    return
                except Trunk09Error as exc:
                    last_error = exc
                    log_event(
                        "llm_attempt_failed",
                        level="WARNING",
                        provider=provider.provider.value,
                        model=provider.model,
                        error_code=exc.code.value,
                    )
                    # Never splice fallback tokens after output has started streaming.
                    if emitted_any:
                        raise
                    if not exc.retryable or attempt + 1 >= attempts:
                        break

        raise last_error or Trunk09Error(
            ErrorCode.LLM_PROVIDER_ERROR,
            "All configured LLM providers failed",
            retryable=False,
        )


def _instantiate_provider(
    kind: ProviderKind,
    model: str,
    settings: AppSettings,
) -> LLMProvider | None:
    api_key = settings.api_key_for(kind)
    if not api_key:
        return None
    if kind == ProviderKind.OPENAI:
        return OpenAIProvider(
            api_key=api_key,
            model=model,
            base_url=str(settings.openai_base_url) if settings.openai_base_url else "https://api.openai.com/v1",
        )
    if kind == ProviderKind.GOOGLE_GEMINI:
        return GeminiProvider(api_key=api_key, model=model)
    if kind == ProviderKind.ANTHROPIC:
        return AnthropicProvider(api_key=api_key, model=model)
    if kind == ProviderKind.OPENAI_COMPATIBLE:
        if not settings.openai_compat_base_url:
            raise ValueError("OPENAI_COMPAT_BASE_URL must be set for openai_compatible provider")
        return OpenAICompatProvider(
            api_key=api_key,
            model=model,
            base_url=str(settings.openai_compat_base_url),
        )
    return None


def build_router_from_settings(settings: AppSettings) -> LLMRouter | None:
    """Build an LLMRouter from env settings; returns None when no API keys are configured."""
    providers: list[LLMProvider] = []
    primary = _instantiate_provider(settings.llm_primary_provider, settings.llm_primary_model, settings)
    if primary is not None:
        providers.append(primary)
    for kind, model in settings.parsed_fallback_chain():
        candidate = _instantiate_provider(kind, model, settings)
        if candidate is not None:
            providers.append(candidate)
    if not providers:
        return None
    return LLMRouter(providers, max_retries=settings.llm_max_retries)

