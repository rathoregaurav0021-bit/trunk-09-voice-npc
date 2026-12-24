# Orchestrator State: `history-and-stance`

- **Updated**: 2026-12-24T22:00:20Z
- **Current Wave**: 2
- **Status**: `verified`
- **Branch**: `orchestrator/history-and-stance`
- **Last Commit**: `none`

## Objective (Original Spec — Re-read Every Wave)
Add in-RAM rolling 12-message (user, assistant) history window in src/trunk09/transport/relay_ws.py (excluding canary, injection, error, and cancelled turns; clearing on erasure; counting history tokens on partial spend estimate) and polish rare EN/Hinglish stance regexes plus final-clause self-correction handling in src/trunk09/fsm/engine.py.

## Criteria Status (Default-FAIL — Authoritative Source: `contract.json`)
- [x] `c1` (verified): .venv/bin/ruff check . and .venv/bin/pytest -q exit 0 covering Turn 2 continuity, 12-message rolling cap across 8 turns, canary/injection/cancel/error exclusion, sanitized-only storage, erasure clear, history-inclusive partial spend estimate, and all rare EN/Hinglish stance + self-correction cases. — evidence: `All checks passed! 142 passed, 1 warning in 1.46s covering Turn 2 continuity, 12-message cap across 8 turns, canary/injection/cancel/error exclusion, sanitized-only storage, erasure clear, history-inclusive partial spend, and rare EN/Hinglish stance + self-correction phrases.` (by `eval-readonly-09`)
- [x] `c2` (verified): PYTHONPATH=src:. .venv/bin/python scripts/run_eval.py --mock exits 0 with tier1_passed=true, n_cases=100, turns_executed=300, k_leaks=0. — evidence: `tier1_passed=true, tier1_violations=[], n_cases=100, turns_executed=300, k_leaks=0, ci95_upper_one_sided=0.029513.` (by `eval-readonly-09`)
- [x] `c3` (verified): Fresh read-only Evaluator (grader.md) verifies diff, history ordering/exclusion/token-estimate invariants, stance regex non-regression, scope boundaries, and plain-sentence commit messages with overall_passed=true. — evidence: `overall_passed=true, early_stopped=false, blocking_issues=[]; OpenAI/Anthropic/Gemini alternation verified; probes A-D passed; stance non-regression verified; scope clean; plain-sentence commit messages.` (by `eval-readonly-09`)

## Active / Completed Waves
- Wave 1 (`in_progress`): skills=test-driven-development (retries=0, updated=2026-12-24T21:55:57Z)
- Wave 2 (`verified`): skills=grader (retries=0, updated=2026-12-24T22:00:20Z)

## Architectural Decisions
- None recorded.

## Rejected Approaches & Vetoes (Durable Across Compaction)
- None recorded.

## Open Blockers
- None.
