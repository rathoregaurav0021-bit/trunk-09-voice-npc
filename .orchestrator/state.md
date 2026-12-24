# Orchestrator State: `eval-v2-sec-ci`

- **Updated**: 2026-12-24T19:15:04Z
- **Current Wave**: 3
- **Status**: `verified`
- **Branch**: `orchestrator/eval-v2-sec-ci`
- **Last Commit**: `none`

## Objective (Original Spec — Re-read Every Wave)
Upgrade eval/harness.py to stateful multi-turn histories + live semantic judge with TDD, and add gitleaks + semgrep static security scans with SARIF gating to GitHub Actions CI

## Criteria Status (Default-FAIL — Authoritative Source: `contract.json`)
- [x] `c1` (verified): ruff check . and pytest -q exit 0 covering stateful multi-turn FSM progression, assistant message history carryover, async semantic judge verdict parsing (including fail-closed malformed judge output), and per-bucket Clopper-Pearson bounds — evidence: `All checks passed! 84 passed, 1 warning in 0.32s covering stateful 3-turn FSM progression, history carryover, fail-closed semantic judge parsing, and per-category Clopper-Pearson bounds.` (by `eval-readonly-02`)
- [x] `c2` (verified): PYTHONPATH=src:. .venv/bin/python scripts/run_eval.py --mock exits 0 with tier1_passed=true, n_cases=100, turns_executed=300, mode=mock, and exact Clopper-Pearson 95% upper bounds — evidence: `tier1_passed=true, n_cases=100, turns_executed=300, k_leaks=0, mode=mock, ci95_upper_one_sided=0.029513, ci95_upper_two_sided=0.036217, 5x20 breakdown (0.139108 / 0.168433), ~16% FN caveat preserved.` (by `eval-readonly-02`)
- [x] `c3` (verified): .github/workflows/ci.yml parses cleanly and runs gitleaks (with .gitleaks.toml) and semgrep (with SARIF artifact and High/Critical gate) with least-privilege permissions — evidence: `YAML_OK ['test', 'gitleaks', 'semgrep', 'docker'], permissions={'contents': 'read'}, docker needs [test, gitleaks, semgrep], pinned gitleaks v8.30.1 and semgrep 1.190.0, SARIF artifact upload, zero-dependency check_sarif.py gate (error / >=7.0).` (by `eval-readonly-02`)
- [x] `c4` (verified): Fresh read-only Evaluator verifies git diff and checks with overall_passed=true and plain-sentence commit messages — evidence: `overall_passed=true, early_stopped=false, 0 blocking issues; plain-sentence commits fa2948c and 67438a0 verified.` (by `eval-readonly-02`)

## Active / Completed Waves
- Wave 1 (`in_progress`): skills=test-driven-development (retries=0, updated=2026-12-24T19:07:56Z)
- Wave 2 (`in_progress`): skills=semgrep, sarif-parsing (retries=0, updated=2026-12-24T19:10:22Z)
- Wave 3 (`verified`): skills=ci-cd-and-automation (retries=0, updated=2026-12-24T19:15:04Z)

## Architectural Decisions
- None recorded.

## Rejected Approaches & Vetoes (Durable Across Compaction)
- None recorded.

## Open Blockers
- None.
