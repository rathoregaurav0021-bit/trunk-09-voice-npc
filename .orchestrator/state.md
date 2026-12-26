# Orchestrator State: `m3-hypothesis-fuzz`

- **Updated**: 2026-12-26T15:40:35Z
- **Current Wave**: 1
- **Status**: `verified`
- **Branch**: `orchestrator/m3-hypothesis-fuzz`
- **Last Commit**: `none`

## Objective (Original Spec — Re-read Every Wave)
Add deterministic Hypothesis property-based and stateful adversarial fuzzing for StreamingOutboundSanitizer and MysteryStateMachine with reachability, monotonicity, rolling_summary <= 400, <= 35 spoken-word budget, canary split latching, and zero Tier-1 secret exposure invariants

## Criteria Status (Default-FAIL — Authoritative Source: `contract.json`)
- [x] `c1` (verified): pytest -q tests/test_guardrails.py tests/test_fsm.py -k 'property or fuzz' passes with exit 0 — evidence: `9 passed, 48 deselected in 1.83s; covers streaming split invariance, markup/Devanagari/word budget, canary split latching, char-by-char entities, TestFsmStatefulFuzz, 14-node/3-ending reachability, rolling_summary bound, and DTMF rewind regression` (by `eval-readonly-m3`)
- [x] `c2` (verified): ruff check . and full pytest suite pass with exit 0 — evidence: `ruff All checks passed!; pytest 205 passed, 1 warning in 4.71s` (by `eval-readonly-m3`)
- [x] `c3` (verified): hypothesis is added strictly to dev optional-dependencies and all new tests use deterministic settings with zero unresolved genuine bugs — evidence: `hypothesis>=6.115,<7.0 strictly in dev optional-dependencies, .hypothesis/ gitignored, zero 4912 in src/, deterministic settings across all 6 Hypothesis tests, and blocking bug b1 fixed in engine.py:403-422 (EXPLOIT_REPRO_BLOCKED_AND_RESET_OK)` (by `eval-readonly-m3`)

## Active / Completed Waves
- Wave 1 (`verified`): skills=property-based-testing (retries=0, updated=2026-12-26T15:40:35Z)

## Architectural Decisions
- None recorded.

## Rejected Approaches & Vetoes (Durable Across Compaction)
- [2026-12-26T15:39:14Z] **VETO**: eval-readonly-m3 caught real bug in engine.py:407-460: on_dtmf('4912#') rewinds ending/unlocked states to C3_FINAL_CHOICE, inflates trust/tension, and allows overwriting ending_reached; TestFsmStatefulFuzz starved deep traces with 2/7 reset weight

## Open Blockers
- None.
