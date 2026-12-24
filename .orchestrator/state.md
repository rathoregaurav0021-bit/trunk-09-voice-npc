# Orchestrator State: `phrase-streaming`

- **Updated**: 2026-12-24T21:06:33Z
- **Current Wave**: 3
- **Status**: `verified`
- **Branch**: `orchestrator/phrase-streaming`
- **Last Commit**: `none`

## Objective (Original Spec — Re-read Every Wave)
Add pure zero-dependency StreamingOutboundSanitizer in src/trunk09/guardrails/outbound.py and wire it into CallSessionRunner._stream_turn() in src/trunk09/transport/relay_ws.py so Meera speaks at the first safe phrase boundary (last=False) and always closes with last=True, keeping sanitize_outbound() backward-compatible and eval/ untouched.

## Criteria Status (Default-FAIL — Authoritative Source: `contract.json`)
- [x] `c1` (verified): .venv/bin/ruff check . and .venv/bin/pytest -q exit 0 covering split EL -v4 tags, [slow, low voice], split <break>, split HTML-entity + zero-width canary, danda/double-danda boundaries, ellipsis/Mr./11:47 non-splits, inter-phrase spacing, 35-word cross-chunk cap excluding tags, phrase-1 sent before chunk-2 completes via asyncio.Event, guaranteed last=True on normal/empty-tail/Trunk09Error/canary tripwire, and mid-stream cancel after last=False. — evidence: `All checks passed! 120 passed, 1 warning in 1.37s covering split EL v4 tags, [slow, low voice], split <break>, split HTML-entity/zero-width canary, danda/double-danda, ellipsis/abbreviations/time, spacing, 35-word cap, delimited/entity URLs (b1), entity-encoded HTML tags (b2), phrase-1 before chunk-2, empty tail/error/canary/late-error (b3), and mid-stream cancel.` (by `eval-readonly-06`)
- [x] `c2` (verified): PYTHONPATH=src:. .venv/bin/python scripts/run_eval.py --mock exits 0 with tier1_passed=true, n_cases=100, turns_executed=300, k_leaks=0. — evidence: `tier1_passed=true, tier1_violations=[], n_cases=100, turns_executed=300, k_leaks=0.` (by `eval-readonly-06`)
- [x] `c3` (verified): Fresh read-only Evaluator (grader.md) verifies diff, split-boundary invariants, last=True guarantees, spend/cancel interactions, and plain-sentence commit messages with overall_passed=true. — evidence: `overall_passed=true, early_stopped=false, blocking_issues=[]; b1/b2/b3 resolved with 0 leaks and 0 canary failures; 0.355ms avg on 160-char stream; sanitize_outbound intact; eval/ untouched.` (by `eval-readonly-06`)

## Active / Completed Waves
- Wave 1 (`in_progress`): skills=implement, test-driven-development (retries=0, updated=2026-12-24T20:51:37Z)
- Wave 2 (`in_progress`): skills=implement (retries=0, updated=2026-12-24T20:54:09Z)
- Wave 3 (`verified`): skills=grader (retries=0, updated=2026-12-24T21:06:33Z)

## Architectural Decisions
- None recorded.

## Rejected Approaches & Vetoes (Durable Across Compaction)
- [2026-12-24T21:04:07Z] **VETO**: eval-readonly-05 blocked on b1 (delimited/entity URL split leak), b2 (entity-encoded HTML/SSML split leak), and b3 (duplicate last=True on late Trunk09Error after sent_last)

## Open Blockers
- None.
