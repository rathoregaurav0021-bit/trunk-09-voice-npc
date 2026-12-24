# Orchestrator State: `fix-midstream-interrupt`

- **Updated**: 2026-12-24T20:40:26Z
- **Current Wave**: 1
- **Status**: `verified`
- **Branch**: `orchestrator/fix-midstream-interrupt`
- **Last Commit**: `none`

## Objective (Original Spec — Re-read Every Wave)
Refactor CallSessionRunner.run() in src/trunk09/transport/relay_ws.py into a non-blocking asyncio.wait(FIRST_COMPLETED) multiplexer so interrupt, non-empty prompt(last=True), action DTMF (*0/#), and call-duration timeout cancel in-flight LLM generation immediately with deterministic TDD tests

## Criteria Status (Default-FAIL — Authoritative Source: `contract.json`)
- [x] `c1` (verified): ruff check . and pytest -q exit 0 with deterministic asyncio.Event tests covering interrupt mid-TTFT, back-to-back prompt mid-TTFT, empty/noise prompt non-cancellation, *0 DTMF mid-TTFT, duration timeout mid-TTFT, and final-choice pending_end_reason completion — evidence: `All checks passed! 93 passed, 1 warning in 1.35s covering interrupt mid-TTFT, back-to-back prompt, noise prompt, *0 DTMF, duration timeout, C3 ending turn, and b1 spend-check race (CA107).` (by `eval-readonly-04`)
- [x] `c2` (verified): PYTHONPATH=src:. .venv/bin/python scripts/run_eval.py --mock exits 0 with tier1_passed=true, n_cases=100, turns_executed=300, k_leaks=0 — evidence: `tier1_passed=true, n_cases=100, turns_executed=300, k_leaks=0, tier1_violations=[].` (by `eval-readonly-04`)
- [x] `c3` (verified): Fresh read-only Evaluator verifies git diff and concurrency invariants with overall_passed=true and plain-sentence commit messages — evidence: `overall_passed=true, 0 blocking issues; b1 resolved via _harvest_finished_turn(), usage_recorded ordered before await record_spend(), cue_task exceptions suppressed in finally; plain-sentence commits 6df0d95 and 415bb31.` (by `eval-readonly-04`)

## Active / Completed Waves
- Wave 1 (`verified`): skills=test-driven-development (retries=0, updated=2026-12-24T20:40:26Z)

## Architectural Decisions
- None recorded.

## Rejected Approaches & Vetoes (Durable Across Compaction)
- None recorded.

## Open Blockers
- None.
