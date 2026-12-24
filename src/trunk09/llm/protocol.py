"""Shared LLM streaming protocol, request/chunk schemas, and per-model cost registry."""

from __future__ import annotations

from collections.abc import AsyncIterator
from dataclasses import dataclass
from decimal import Decimal
from typing import Literal, Protocol

from pydantic import BaseModel, ConfigDict, Field

from trunk09.types import ProviderKind


class LLMMessage(BaseModel):
    model_config = ConfigDict(frozen=True)

    role: Literal["system", "user", "assistant"]
    content: str


class LLMRequest(BaseModel):
    model_config = ConfigDict(frozen=True)

    messages: tuple[LLMMessage, ...]
    max_tokens: int = Field(default=96, ge=16, le=256)
    temperature: float = Field(default=0.65, ge=0.0, le=1.2)
    stop_sequences: tuple[str, ...] = ()
    ttft_timeout_ms: int = Field(default=2500, ge=500, le=10000)


class LLMUsage(BaseModel):
    model_config = ConfigDict(frozen=True)

    prompt_tokens: int = Field(ge=0)
    completion_tokens: int = Field(ge=0)
    cached_prompt_tokens: int = Field(default=0, ge=0)


class LLMStreamChunk(BaseModel):
    model_config = ConfigDict(frozen=True)

    delta: str
    is_final: bool = False
    usage: LLMUsage | None = None
    provider: ProviderKind
    model: str
    finish_reason: Literal["stop", "length", "content_filter", "error"] | None = None


@dataclass(frozen=True)
class ModelPricing:
    input_per_1m_usd: Decimal
    output_per_1m_usd: Decimal
    cached_input_per_1m_usd: Decimal = Decimal("0")

    def estimate_cost_usd(self, usage: LLMUsage) -> Decimal:
        uncached = max(0, usage.prompt_tokens - usage.cached_prompt_tokens)
        return (
            Decimal(uncached) * self.input_per_1m_usd
            + Decimal(usage.cached_prompt_tokens) * self.cached_input_per_1m_usd
            + Decimal(usage.completion_tokens) * self.output_per_1m_usd
        ) / Decimal("1000000")


# Conservative pricing registry (per 1M tokens); unknown models use safe mini-tier fallback.
DEFAULT_MODEL_PRICING: dict[str, ModelPricing] = {
    "gpt-6-luna": ModelPricing(Decimal("0.10"), Decimal("0.50"), Decimal("0.01")),
    "gpt-4o-mini": ModelPricing(Decimal("0.15"), Decimal("0.60"), Decimal("0.075")),
    "gpt-4.1-mini": ModelPricing(Decimal("0.40"), Decimal("1.60"), Decimal("0.10")),
    "gemini-2.5-flash-lite": ModelPricing(Decimal("0.10"), Decimal("0.40"), Decimal("0.01")),
    "gemini-3.5-flash-lite": ModelPricing(Decimal("0.30"), Decimal("2.50"), Decimal("0.03")),
    "claude-haiku-4-5": ModelPricing(Decimal("1.00"), Decimal("5.00"), Decimal("0.10")),
}

_FALLBACK_PRICING = ModelPricing(Decimal("0.50"), Decimal("2.00"), Decimal("0.10"))


def estimate_cost_for_model(model: str, usage: LLMUsage) -> Decimal:
    pricing = DEFAULT_MODEL_PRICING.get(model, _FALLBACK_PRICING)
    return pricing.estimate_cost_usd(usage)


class LLMProvider(Protocol):
    provider: ProviderKind
    model: str

    async def stream_chat(self, request: LLMRequest) -> AsyncIterator[LLMStreamChunk]: ...
    async def aclose(self) -> None: ...


def approx_token_count(text: str) -> int:
    """Conservative char/4 fallback token count when a provider omits stream usage."""
    return max(1, (len(text) + 3) // 4)

