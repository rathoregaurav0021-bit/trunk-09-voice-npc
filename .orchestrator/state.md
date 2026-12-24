# Orchestrator State: `eval-v2-hardening-merge`

- **Updated**: 2026-12-24T19:22:56Z
- **Current Wave**: 1
- **Status**: `in_progress`
- **Branch**: `orchestrator/eval-v2-sec-ci`
- **Last Commit**: `none`

## Objective (Original Spec — Re-read Every Wave)
Replace dynamic SQL table interpolation in postgres.py purge_expired, exclude bool for call_count in eval/harness.py, require 'runs' in scripts/check_sarif.py, merge orchestrator/eval-v2-sec-ci into main, and push origin main

## Criteria Status (Default-FAIL — Authoritative Source: `contract.json`)
- [x] `c1` (verified): ruff check . and pytest -q exit 0 with regression tests covering static SQL purge queries, bool call_count exclusion, and missing 'runs' exit 2 — evidence: `All checks passed! 86 passed, 1 warning in 0.32s covering static batched purge SQL, bool call_count exclusion, and missing 'runs' exit 2.` (by `eval-readonly-03`)
- [x] `c2` (verified): PYTHONPATH=src:. .venv/bin/python scripts/run_eval.py --mock exits 0 with tier1_passed=true, n_cases=100, turns_executed=300, k_leaks=0 — evidence: `tier1_passed=true, n_cases=100, turns_executed=300, k_leaks=0, ci95_upper_one_sided=0.029513, ci95_upper_two_sided=0.036217.` (by `eval-readonly-03`)
- [x] `c3` (verified): Fresh read-only Evaluator passes git diff with overall_passed=true and plain-sentence commit messages — evidence: `overall_passed=true, 0 blocking issues; static _PURGE_EXPIRED_QUERIES, bool excluded, missing 'runs' fails closed with exit 2; 4 plain-sentence commit messages.` (by `eval-readonly-03`)
- [ ] `c4` (pending): orchestrator/eval-v2-sec-ci fast-forward merges cleanly into main and git push origin main is executed or auth blocker reported honestly

## Active / Completed Waves
- Wave 1 (`verified`): skills=test-driven-development (retries=0, updated=2026-12-24T19:22:56Z)

## Architectural Decisions
- None recorded.

## Rejected Approaches & Vetoes (Durable Across Compaction)
- None recorded.

## Open Blockers
- None.
