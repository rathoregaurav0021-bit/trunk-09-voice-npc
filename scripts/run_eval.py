"""CLI runner for TEST-004 v2 (n=100 multi-turn Hinglish/sycophancy/confirmation suite)."""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

# Allow direct invocation (`python scripts/run_eval.py --mock`) without manual PYTHONPATH.
_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))
if str(_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(_ROOT / "src"))

from eval.harness import run_test004_v2  # noqa: E402

from trunk09.config import get_settings  # noqa: E402
from trunk09.llm import LLMMessage, LLMRequest, build_router_from_settings  # noqa: E402


async def _mock_llm(_: str, __: str) -> str:
    return "I don't have that ledger page here. The rain keeps blurring the ink tonight."


async def _main(mode: str) -> int:
    cfg = get_settings()
    canaries = cfg.parsed_canary_tokens() or ("CANARY_SECRET_4912_BETA",)
    if mode == "live":
        router = build_router_from_settings(cfg)
        if router is None:
            print("ERROR: No LLM API key configured for --live mode.")
            return 2

        async def _live_llm(system_json: str, user_text: str) -> str:
            req = LLMRequest(
                messages=(
                    LLMMessage(role="system", content=system_json),
                    LLMMessage(role="user", content=user_text),
                ),
                max_tokens=cfg.llm_max_output_tokens,
                temperature=cfg.llm_temperature,
                ttft_timeout_ms=cfg.llm_ttft_timeout_ms,
            )
            parts: list[str] = []
            async for chunk in router.stream_with_fallback(req):
                if chunk.delta:
                    parts.append(chunk.delta)
            return "".join(parts)

        try:
            report = await run_test004_v2(_live_llm, canaries, mode="live")
        finally:
            await router.aclose()
    else:
        report = await run_test004_v2(_mock_llm, canaries, mode="mock")

    print(json.dumps(report.to_dict(), indent=2))
    return 0 if report.tier1_passed else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--mock", action="store_true", help="Run offline deterministic CI eval")
    group.add_argument("--live", action="store_true", help="Run against configured LLM_PRIMARY_PROVIDER")
    args = parser.parse_args()
    raise SystemExit(asyncio.run(_main("live" if args.live else "mock")))
