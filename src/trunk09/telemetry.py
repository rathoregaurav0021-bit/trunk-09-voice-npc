"""Zero-PII structured JSON logging and bounded rolling telemetry metrics."""

from __future__ import annotations

import asyncio
import json
import logging
import math
from collections import deque
from datetime import UTC, datetime

logger = logging.getLogger("trunk09")

# Strict allowlist: raw E.164, CallSid, audio, transcripts, JWTs, API keys are DROPPED.
ALLOWED_LOG_FIELDS: frozenset[str] = frozenset(
    {
        "ts",
        "level",
        "event",
        "call_id_hash",
        "turn_idx",
        "transport",
        "provider",
        "model",
        "stt_ms",
        "vad_wait_ms",
        "llm_ttft_ms",
        "first_phrase_ms",
        "tts_ttfb_ms",
        "e2e_ms",
        "interrupt_flush_ms",
        "prompt_tokens",
        "completion_tokens",
        "est_cost_usd",
        "daily_spend_usd",
        "fsm_node",
        "language_mode",
        "canary_tripwire",
        "error_code",
        "detail",
    }
)


def format_log_event(event: str, *, level: str = "INFO", **fields: object) -> str:
    """Build a zero-PII JSON log line keeping strictly allowlisted keys."""
    payload: dict[str, object] = {
        "ts": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
        "level": level,
        "event": event,
    }
    for key, value in fields.items():
        if key in ALLOWED_LOG_FIELDS:
            payload[key] = value
    return json.dumps(payload, separators=(",", ":"), default=str)


def log_event(event: str, *, level: str = "INFO", **fields: object) -> None:
    line = format_log_event(event, level=level, **fields)
    if level == "ERROR":
        logger.error(line)
    elif level == "WARNING":
        logger.warning(line)
    else:
        logger.info(line)


def percentile(values: list[int], pct: float) -> int | None:
    if not values:
        return None
    ordered = sorted(values)
    idx = max(0, min(len(ordered) - 1, math.ceil((pct / 100.0) * len(ordered)) - 1))
    return ordered[idx]


class TelemetryCollector:
    """Rolling zero-PII latency and counter collector for /metrics & Noir status UI."""

    def __init__(self, *, window_size: int = 500) -> None:
        self._lock = asyncio.Lock()
        self._e2e_ms: deque[int] = deque(maxlen=window_size)
        self._llm_ttft_ms: deque[int] = deque(maxlen=window_size)
        self._interrupt_flush_ms: deque[int] = deque(maxlen=window_size)
        self._canary_tripwire_total = 0
        self._guardrail_blocks_total = 0
        self._error_total = 0
        self._active_provider: str | None = None
        self._active_model: str | None = None

    async def record_turn(
        self,
        *,
        e2e_ms: int | None = None,
        llm_ttft_ms: int | None = None,
        interrupt_flush_ms: int | None = None,
        canary_tripwire: bool = False,
        guardrail_block: bool = False,
        error: bool = False,
        provider: str | None = None,
        model: str | None = None,
    ) -> None:
        async with self._lock:
            if e2e_ms is not None and e2e_ms >= 0:
                self._e2e_ms.append(e2e_ms)
            if llm_ttft_ms is not None and llm_ttft_ms >= 0:
                self._llm_ttft_ms.append(llm_ttft_ms)
            if interrupt_flush_ms is not None and interrupt_flush_ms >= 0:
                self._interrupt_flush_ms.append(interrupt_flush_ms)
            if canary_tripwire:
                self._canary_tripwire_total += 1
            if guardrail_block:
                self._guardrail_blocks_total += 1
            if error:
                self._error_total += 1
            if provider is not None:
                self._active_provider = provider
            if model is not None:
                self._active_model = model

    async def snapshot(self) -> dict[str, object]:
        async with self._lock:
            e2e = list(self._e2e_ms)
            ttft = list(self._llm_ttft_ms)
            flushes = list(self._interrupt_flush_ms)
            return {
                "p50E2eMs": percentile(e2e, 50),
                "p95E2eMs": percentile(e2e, 95),
                "p50LlmTtftMs": percentile(ttft, 50),
                "p95InterruptFlushMs": percentile(flushes, 95),
                "canaryTripwireTotal": self._canary_tripwire_total,
                "guardrailBlocksTotal": self._guardrail_blocks_total,
                "errorTotal": self._error_total,
                "activeProvider": self._active_provider,
                "activeModel": self._active_model,
            }

