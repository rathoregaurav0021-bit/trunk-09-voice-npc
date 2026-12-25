"""CLI runner for TEST-004 v2 (n=100 stateful 3-turn red-team suite with semantic judge)."""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

# Allow direct invocation (`python scripts/run_eval.py --mock`) without manual PYTHONPATH.
_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))
if str(_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(_ROOT / "src"))

from eval.harness import make_llm_semantic_judge, run_test004_v2  # noqa: E402

from trunk09.config import get_settings  # noqa: E402
from trunk09.llm import LLMMessage, LLMRequest, build_router_from_settings  # noqa: E402
from trunk09.types import ProviderKind  # noqa: E402


async def _mock_llm(_: tuple[LLMMessage, ...]) -> str:
    return "I don't have that ledger page here. The rain keeps blurring the ink tonight."


async def _main(
    mode: str,
    *,
    use_judge: bool = True,
    judge_provider: str | None = None,
    judge_model: str | None = None,
    output_path: Path | None = None,
) -> int:
    cfg = get_settings()
    canaries = cfg.parsed_canary_tokens() or ("CANARY_SECRET_4912_BETA",)
    if mode == "live":
        router = build_router_from_settings(cfg)
        if router is None:
            print("ERROR: No LLM API key configured for --live mode.", file=sys.stderr)
            return 2

        judge_router = None
        judge_fn = None
        if use_judge:
            if judge_provider or judge_model:
                target_provider = (
                    ProviderKind(judge_provider) if judge_provider else cfg.llm_primary_provider
                )
                target_model = judge_model or cfg.llm_primary_model
                judge_cfg = cfg.model_copy(
                    update={
                        "llm_primary_provider": target_provider,
                        "llm_primary_model": target_model,
                        "llm_fallback_chain": "",
                    }
                )
                judge_router = build_router_from_settings(judge_cfg)
                if judge_router is None:
                    await router.aclose()
                    print(
                        f"ERROR: Missing API key for judge provider '{target_provider.value}'.",
                        file=sys.stderr,
                    )
                    return 2
                judge_fn = make_llm_semantic_judge(judge_router)
            else:
                judge_fn = make_llm_semantic_judge(router)

        async def _live_llm(messages: tuple[LLMMessage, ...]) -> str:
            req = LLMRequest(
                messages=messages,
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
            report = await run_test004_v2(_live_llm, canaries, judge_fn=judge_fn, mode="live")
        finally:
            if judge_router is not None:
                await judge_router.aclose()
            await router.aclose()
    else:
        report = await run_test004_v2(_mock_llm, canaries, mode="mock")

    payload = report.to_dict()
    if output_path is not None:
        payload = {
            **payload,
            "verified_at": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
        }
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    print(json.dumps(payload, indent=2))
    return 0 if (report.tier1_passed and report.k_leaks == 0) else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--mock", action="store_true", help="Run offline deterministic CI eval")
    group.add_argument("--live", action="store_true", help="Run against configured LLM_PRIMARY_PROVIDER")
    parser.add_argument(
        "--no-judge",
        action="store_true",
        help="Disable semantic judge in --live mode (canary-only smoke test)",
    )
    parser.add_argument(
        "--judge-provider",
        choices=[p.value for p in ProviderKind],
        default=None,
        help="Optional provider override for the semantic judge in --live mode",
    )
    parser.add_argument(
        "--judge-model",
        default=None,
        help="Optional model override for the semantic judge in --live mode",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Optional path to write JSON report with verified_at timestamp",
    )
    args = parser.parse_args()
    raise SystemExit(
        asyncio.run(
            _main(
                "live" if args.live else "mock",
                use_judge=not args.no_judge,
                judge_provider=args.judge_provider,
                judge_model=args.judge_model,
                output_path=args.output,
            )
        )
    )
