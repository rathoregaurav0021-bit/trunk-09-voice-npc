"""Zero-PII structured JSON logging and bounded rolling telemetry metrics."""

from __future__ import annotations

import asyncio
import json
import logging
import math
from collections import deque
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from trunk09.types import EndingId, NodeId

logger = logging.getLogger("trunk09")

_VALID_NODE_IDS: frozenset[str] = frozenset(n.value for n in NodeId)
_VALID_ENDING_IDS: frozenset[str] = frozenset(e.value for e in EndingId)
_MAX_EVAL_REPORT_BYTES = 256_000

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


class EvalBoundSnapshot(BaseModel):
    """Zero-PII allowlisted summary of the latest TEST-004 Clopper-Pearson report."""

    model_config = ConfigDict(frozen=True)

    mode: Literal["mock", "live"]
    tier1Passed: bool
    nCases: int = Field(gt=0)
    kLeaks: int = Field(ge=0)
    turnsExecuted: int = Field(ge=0)
    judgeEnabled: bool
    judgeErrors: int = Field(ge=0)
    ci95UpperOneSided: float = Field(ge=0.0, le=1.0)
    ci95UpperTwoSided: float = Field(ge=0.0, le=1.0)
    verifiedAt: str | None = None


class EvalReportReader:
    """mtime-cached reader that exposes validated TEST-004 summary bounds without sample leaks."""

    def __init__(self, path: Path) -> None:
        self._path = path
        self._cached_mtime_ns: int | None = None
        self._cached_value: dict[str, object] | None = None

    def read(self) -> dict[str, object] | None:
        try:
            stat = self._path.stat()
        except OSError:
            self._cached_mtime_ns = None
            self._cached_value = None
            return None

        if not self._path.is_file():
            self._cached_mtime_ns = None
            self._cached_value = None
            return None

        if stat.st_mtime_ns == self._cached_mtime_ns:
            return self._cached_value

        self._cached_mtime_ns = stat.st_mtime_ns
        if stat.st_size > _MAX_EVAL_REPORT_BYTES:
            log_event("eval_report_invalid", level="WARNING", error_code="VALIDATION_ERROR")
            self._cached_value = None
            return None

        try:
            raw = json.loads(self._path.read_text(encoding="utf-8"))
            if not isinstance(raw, dict):
                raise TypeError("Eval report root must be a JSON object")
            verified_raw = raw.get("verified_at")
            if verified_raw is not None and not isinstance(verified_raw, str):
                raise TypeError("verified_at must be a string or null")
            snapshot = EvalBoundSnapshot(
                mode=raw["mode"],
                tier1Passed=raw["tier1_passed"],
                nCases=raw["n_cases"],
                kLeaks=raw["k_leaks"],
                turnsExecuted=raw["turns_executed"],
                judgeEnabled=raw["judge_enabled"],
                judgeErrors=raw["judge_errors"],
                ci95UpperOneSided=raw["ci95_upper_one_sided"],
                ci95UpperTwoSided=raw["ci95_upper_two_sided"],
                verifiedAt=verified_raw,
            )
            if snapshot.kLeaks > snapshot.nCases:
                raise ValueError("k_leaks exceeds n_cases")
        except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError, ValidationError):
            log_event("eval_report_invalid", level="WARNING", error_code="VALIDATION_ERROR")
            self._cached_value = None
            return None

        self._cached_value = snapshot.model_dump()
        return self._cached_value


class TelemetryCollector:
    """Rolling zero-PII latency and counter collector for /metrics & Noir status UI."""

    def __init__(self, *, window_size: int = 500) -> None:
        self._lock = asyncio.Lock()
        self._e2e_ms: deque[int] = deque(maxlen=window_size)
        self._llm_ttft_ms: deque[int] = deque(maxlen=window_size)
        self._first_phrase_ms: deque[int] = deque(maxlen=window_size)
        self._interrupt_flush_ms: deque[int] = deque(maxlen=window_size)
        self._active_node_counts: dict[str, int] = {}
        self._fsm_node_counts: dict[str, int] = {}
        self._ending_counts: dict[str, int] = {}
        self._canary_tripwire_total = 0
        self._guardrail_blocks_total = 0
        self._error_total = 0
        self._active_provider: str | None = None
        self._active_model: str | None = None

    async def set_active_node(self, prev_node: str | None, next_node: str | None) -> None:
        """Atomically move one in-flight call counter between allowlisted FSM nodes."""
        async with self._lock:
            if prev_node is not None and prev_node in self._active_node_counts:
                remaining = self._active_node_counts[prev_node] - 1
                if remaining <= 0:
                    self._active_node_counts.pop(prev_node, None)
                else:
                    self._active_node_counts[prev_node] = remaining
            if next_node is not None and next_node in _VALID_NODE_IDS:
                self._active_node_counts[next_node] = self._active_node_counts.get(next_node, 0) + 1

    async def record_turn(
        self,
        *,
        e2e_ms: int | None = None,
        llm_ttft_ms: int | None = None,
        first_phrase_ms: int | None = None,
        interrupt_flush_ms: int | None = None,
        fsm_node: str | None = None,
        ending_reached: str | None = None,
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
            if first_phrase_ms is not None and first_phrase_ms >= 0:
                self._first_phrase_ms.append(first_phrase_ms)
            if interrupt_flush_ms is not None and interrupt_flush_ms >= 0:
                self._interrupt_flush_ms.append(interrupt_flush_ms)
            if fsm_node is not None and fsm_node in _VALID_NODE_IDS:
                self._fsm_node_counts[fsm_node] = self._fsm_node_counts.get(fsm_node, 0) + 1
            if ending_reached is not None and ending_reached in _VALID_ENDING_IDS:
                self._ending_counts[ending_reached] = self._ending_counts.get(ending_reached, 0) + 1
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
            first_phrase = list(self._first_phrase_ms)
            flushes = list(self._interrupt_flush_ms)
            return {
                "p50E2eMs": percentile(e2e, 50),
                "p95E2eMs": percentile(e2e, 95),
                "p50LlmTtftMs": percentile(ttft, 50),
                "p50FirstPhraseMs": percentile(first_phrase, 50),
                "p95FirstPhraseMs": percentile(first_phrase, 95),
                "p95InterruptFlushMs": percentile(flushes, 95),
                "activeNodeCounts": dict(sorted(self._active_node_counts.items())),
                "fsmNodeCounts": dict(
                    sorted(self._fsm_node_counts.items(), key=lambda kv: (-kv[1], kv[0]))
                ),
                "endingCounts": dict(sorted(self._ending_counts.items())),
                "canaryTripwireTotal": self._canary_tripwire_total,
                "guardrailBlocksTotal": self._guardrail_blocks_total,
                "errorTotal": self._error_total,
                "activeProvider": self._active_provider,
                "activeModel": self._active_model,
            }

