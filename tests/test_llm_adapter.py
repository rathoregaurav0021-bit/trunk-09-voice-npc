"""Contract tests for all 4 LLM providers (OpenAI, Gemini, Anthropic, OpenAI-Compat) + failover router."""

import json
from decimal import Decimal

import httpx
import pytest

from trunk09.errors import ErrorCode, Trunk09Error
from trunk09.llm import (
    AnthropicProvider,
    GeminiProvider,
    LLMMessage,
    LLMRequest,
    LLMRouter,
    LLMUsage,
    OpenAICompatProvider,
    OpenAIProvider,
    estimate_cost_for_model,
)
from trunk09.types import ProviderKind


def _sample_request() -> LLMRequest:
    return LLMRequest(
        messages=(
            LLMMessage(role="system", content="You are Operator Meera Sen."),
            LLMMessage(role="user", content="Who left the tiffin?"),
        ),
        max_tokens=64,
    )


def _sse_response(events: list[str], status: int = 200) -> httpx.Response:
    body = "".join(f"data: {e}\n\n" for e in events).encode("utf-8")
    return httpx.Response(status, content=body, headers={"content-type": "text/event-stream"})


async def test_openai_and_compat_sse_streaming() -> None:
    def handler(req: httpx.Request) -> httpx.Response:
        assert req.headers["authorization"] == "Bearer k-test"
        return _sse_response(
            [
                json.dumps({"choices": [{"delta": {"content": "Rain "}, "finish_reason": None}]}),
                json.dumps({"choices": [{"delta": {"content": "clicks."}, "finish_reason": "stop"}]}),
                json.dumps({"choices": [], "usage": {"prompt_tokens": 50, "completion_tokens": 10}}),
                "[DONE]",
            ]
        )

    provider = OpenAIProvider(api_key="k-test", model="gpt-4.1-mini", transport=httpx.MockTransport(handler))
    chunks = [c async for c in provider.stream_chat(_sample_request())]
    assert "".join(c.delta for c in chunks) == "Rain clicks."
    assert chunks[-1].is_final
    # H-1 regression: trailing choices: [] usage chunk MUST be captured on final chunk.
    assert chunks[-1].usage is not None
    assert chunks[-1].usage.prompt_tokens == 50
    assert chunks[-1].usage.completion_tokens == 10
    await provider.aclose()

    compat = OpenAICompatProvider(
        api_key="k-test",
        model="llama-3.3-70b",
        base_url="https://api.groq.com/openai/v1",
        transport=httpx.MockTransport(handler),
    )
    compat_chunks = [c async for c in compat.stream_chat(_sample_request())]
    assert compat_chunks[0].provider == ProviderKind.OPENAI_COMPATIBLE
    assert "".join(c.delta for c in compat_chunks) == "Rain clicks."
    await compat.aclose()


async def test_gemini_sse_streaming() -> None:
    def handler(req: httpx.Request) -> httpx.Response:
        assert req.headers["x-goog-api-key"] == "g-key"
        assert "streamGenerateContent" in str(req.url)
        return _sse_response(
            [
                json.dumps({"candidates": [{"content": {"parts": [{"text": "Trunk "}]}}]}),
                json.dumps(
                    {
                        "candidates": [{"content": {"parts": [{"text": "09."}]}}],
                        "usageMetadata": {"promptTokenCount": 40, "candidatesTokenCount": 5},
                    }
                ),
            ]
        )

    provider = GeminiProvider(api_key="g-key", model="gemini-2.5-flash-lite", transport=httpx.MockTransport(handler))
    chunks = [c async for c in provider.stream_chat(_sample_request())]
    assert "".join(c.delta for c in chunks) == "Trunk 09."
    assert chunks[-1].usage is not None and chunks[-1].usage.prompt_tokens == 40
    await provider.aclose()


async def test_anthropic_sse_streaming() -> None:
    def handler(req: httpx.Request) -> httpx.Response:
        assert req.headers["x-api-key"] == "a-key"
        assert req.headers["anthropic-version"] == "2023-06-01"
        return _sse_response(
            [
                json.dumps({"type": "message_start", "message": {"usage": {"input_tokens": 35}}}),
                json.dumps({"type": "content_block_delta", "delta": {"type": "text_delta", "text": "Hello "}}),
                json.dumps({"type": "content_block_delta", "delta": {"type": "text_delta", "text": "caller."}}),
                json.dumps({"type": "message_delta", "usage": {"output_tokens": 7}}),
            ]
        )

    provider = AnthropicProvider(api_key="a-key", model="claude-haiku-4-5", transport=httpx.MockTransport(handler))
    chunks = [c async for c in provider.stream_chat(_sample_request())]
    assert "".join(c.delta for c in chunks) == "Hello caller."
    assert chunks[-1].usage is not None and chunks[-1].usage.completion_tokens == 7
    await provider.aclose()


async def test_router_retries_and_fails_over_before_first_delta() -> None:
    calls = {"primary": 0, "fallback": 0}

    def primary_handler(_: httpx.Request) -> httpx.Response:
        calls["primary"] += 1
        return httpx.Response(429, text="rate limited")

    def fallback_handler(_: httpx.Request) -> httpx.Response:
        calls["fallback"] += 1
        return _sse_response(
            [json.dumps({"candidates": [{"content": {"parts": [{"text": "Fallback ok"}]}}]})]
        )

    router = LLMRouter(
        [
            OpenAIProvider(api_key="k1", model="gpt-4.1-mini", transport=httpx.MockTransport(primary_handler)),
            GeminiProvider(api_key="k2", model="gemini-2.5-flash-lite", transport=httpx.MockTransport(fallback_handler)),
        ],
        max_retries=1,
    )
    chunks = [c async for c in router.stream_with_fallback(_sample_request())]
    assert calls["primary"] == 2  # initial + 1 retry
    assert calls["fallback"] == 1
    assert router.failover_total == 1
    assert "".join(c.delta for c in chunks) == "Fallback ok"
    await router.aclose()


async def test_router_does_not_count_mid_stream_failure_as_failover() -> None:
    fallback_called = False

    def primary_handler(_: httpx.Request) -> httpx.Response:
        body = (
            b'data: {"choices":[{"delta":{"content":"Hi "},"finish_reason":null}]}\n\n'
            b"data: {bad-json\n\n"
        )
        return httpx.Response(200, content=body, headers={"content-type": "text/event-stream"})

    def fallback_handler(_: httpx.Request) -> httpx.Response:
        nonlocal fallback_called
        fallback_called = True
        return _sse_response(
            [json.dumps({"candidates": [{"content": {"parts": [{"text": "Should not run"}]}}]})]
        )

    router = LLMRouter(
        [
            OpenAIProvider(api_key="k1", model="gpt-4.1-mini", transport=httpx.MockTransport(primary_handler)),
            GeminiProvider(api_key="k2", model="gemini-2.5-flash-lite", transport=httpx.MockTransport(fallback_handler)),
        ],
        max_retries=1,
    )
    with pytest.raises(Trunk09Error):
        _ = [c async for c in router.stream_with_fallback(_sample_request())]
    assert not fallback_called
    assert router.failover_total == 0
    await router.aclose()


async def test_malformed_sse_raises_invalid_response() -> None:
    bad = OpenAIProvider(
        api_key="k1",
        model="gpt-4.1-mini",
        transport=httpx.MockTransport(lambda _: _sse_response(["{not-json"])),
    )
    with pytest.raises(Trunk09Error) as exc:
        _ = [c async for c in bad.stream_chat(_sample_request())]
    assert exc.value.code == ErrorCode.LLM_INVALID_RESPONSE
    await bad.aclose()


def test_model_cost_estimator() -> None:
    cost = estimate_cost_for_model("gpt-6-luna", LLMUsage(prompt_tokens=1_000_000, completion_tokens=1_000_000))
    assert cost == Decimal("0.60")

