# Orchestrator State: `mystery-npc-brain`

- **Updated**: 2026-12-24T21:47:10Z
- **Current Wave**: 2
- **Status**: `verified`
- **Branch**: `orchestrator/mystery-npc-brain`
- **Last Commit**: `none`

## Objective (Original Spec — Re-read Every Wave)
Upgrade positive-only FSM in src/trunk09/fsm/ (nodes.py, prompts.py, engine.py) with balanced ambiguous suspect dossiers (Rao, Bhat, Nair), deterministic suspect-heat counter-clue pushback (EN/Hinglish/Devanagari), deterministic rolling_summary updates (<=400 chars) + stance-flip contradiction hints, and soft plot-gravity escalation (turns_in_node), keeping relay_ws.py, eval/, and DB schema untouched.

## Criteria Status (Default-FAIL — Authoritative Source: `contract.json`)
- [x] `c1` (verified): .venv/bin/ruff check . and .venv/bin/pytest -q exit 0 covering suspect-heat accrual (EN/HI/Hinglish), counter-clue rotation favoring another suspect, injection-flagged turn non-poisoning, deterministic rolling_summary <=400 chars, contradiction detection (accuse->defend, defend->accuse, A->B switch), turns_in_node escalation (>=2, 3, >=4) + reset on node change/call start, and Tier-1 non-exposure across all 14 nodes x populated hint states. — evidence: `All checks passed! 131 passed, 1 warning in 1.38s covering EN/HI/Hinglish heat accrual, rival-alternating counter clues, negated defend regression (b1), Call #1-safe clues and ending suppression (b2), injection non-poisoning, rolling_summary <=400 chars, turns_in_node escalation/resets, and exhaustive Tier-1 dynamic-hint sweep.` (by `eval-readonly-08`)
- [x] `c2` (verified): PYTHONPATH=src:. .venv/bin/python scripts/run_eval.py --mock exits 0 with tier1_passed=true, n_cases=100, turns_executed=300, k_leaks=0. — evidence: `tier1_passed=true, tier1_violations=[], n_cases=100, turns_executed=300, k_leaks=0, ci95_upper_one_sided=0.029513, ci95_upper_two_sided=0.036217.` (by `eval-readonly-08`)
- [x] `c3` (verified): Fresh read-only Evaluator (grader.md) verifies diff, suspect-balance fairness, <=400-char Postgres constraint safety, scope boundaries, and plain-sentence commit messages with overall_passed=true. — evidence: `overall_passed=true, early_stopped=false, blocking_issues=[]; b1 and b2 resolved; 3x3 balanced dossiers and 3x4 rival-alternating counter clues; rolling_summary <=400 chars; choices_flags strictly bool|str|int; relay_ws.py/eval/migrations untouched; plain-sentence commit messages.` (by `eval-readonly-08`)

## Active / Completed Waves
- Wave 1 (`in_progress`): skills=mattpocock-tdd (retries=0, updated=2026-12-24T21:39:44Z)
- Wave 2 (`verified`): skills=grader (retries=0, updated=2026-12-24T21:47:10Z)

## Architectural Decisions
- None recorded.

## Rejected Approaches & Vetoes (Durable Across Compaction)
- [2026-12-24T21:45:31Z] **VETO**: eval-readonly-07 blocked on b1 (negated defend phrases misclassified as defend; never did it as accuse) and b2 (COUNTER_CLUE_BANK leaked twelfth bell / metal drawer / brass tiffin / Tag #047 into Call #1)

## Open Blockers
- None.
