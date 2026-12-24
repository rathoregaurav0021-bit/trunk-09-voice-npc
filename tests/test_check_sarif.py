"""Unit and CLI tests for the zero-dependency SARIF 2.1.0 CI gate (scripts/check_sarif.py)."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest
from scripts import check_sarif


@pytest.fixture(autouse=True)
def _isolate_ci_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Prevent GitHub Actions runner env vars from redirecting stdout summaries in unit tests."""
    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)


def _write_sarif(path: Path, payload: Any) -> Path:
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def _make_doc(*runs: dict[str, Any]) -> dict[str, Any]:
    return {"version": "2.1.0", "runs": list(runs)}


def _make_run(
    tool_name: str,
    results: list[dict[str, Any]],
    rules: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    driver: dict[str, Any] = {"name": tool_name}
    if rules is not None:
        driver["rules"] = rules
    return {"tool": {"driver": driver}, "results": results}


def test_rule_only_severity_via_rule_index(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    sarif = _write_sarif(
        tmp_path / "rule_only.sarif",
        _make_doc(
            _make_run(
                "semgrep",
                rules=[
                    {"id": "py.err", "defaultConfiguration": {"level": "error"}},
                    {"id": "py.warn", "defaultConfiguration": {"level": "warning"}},
                ],
                results=[
                    {
                        "ruleIndex": 1,
                        "message": {"text": "Warn only"},
                        "locations": [{"physicalLocation": {"artifactLocation": {"uri": "src/a.py"}}}],
                    }
                ],
            )
        ),
    )

    assert check_sarif.main([str(sarif), "--no-annotations"]) == 0
    assert check_sarif.main([str(sarif), "--fail-level", "warning", "--no-annotations"]) == 1
    out = capsys.readouterr().out
    assert "PASS" in out
    assert "FAIL" in out

    # Error-level rule blocks at default fail-level=error.
    sarif_err = _write_sarif(
        tmp_path / "rule_err.sarif",
        _make_doc(
            _make_run(
                "semgrep",
                rules=[{"id": "py.err", "defaultConfiguration": {"level": "error"}}],
                results=[
                    {
                        "ruleIndex": 0,
                        "message": {"text": "Rule error"},
                        "locations": [{"physicalLocation": {"artifactLocation": {"uri": "src/a.py"}}}],
                    }
                ],
            )
        ),
    )
    assert check_sarif.main([str(sarif_err), "--no-annotations"]) == 1


def test_rule_id_only_lookup_without_rule_index(tmp_path: Path) -> None:
    sarif = _write_sarif(
        tmp_path / "rule_id.sarif",
        _make_doc(
            _make_run(
                "semgrep",
                rules=[
                    {
                        "id": "custom.sqli",
                        "defaultConfiguration": {"level": "warning"},
                        "properties": {"security-severity": "8.8"},
                    }
                ],
                results=[
                    {
                        "ruleId": "custom.sqli",
                        "message": {"text": "Parameterized query missing"},
                        "locations": [
                            {
                                "physicalLocation": {
                                    "artifactLocation": {"uri": "src/db.py"},
                                    "region": {"startLine": 42},
                                }
                            }
                        ],
                    }
                ],
            )
        ),
    )

    findings = check_sarif.parse_sarif_file(
        sarif,
        fail_level="error",
        min_security_severity=7.0,
        fail_on_tools=frozenset(),
    )
    assert len(findings) == 1
    assert findings[0].rule_id == "custom.sqli"
    assert findings[0].level == "warning"
    assert findings[0].security_severity == 8.8
    assert findings[0].blocking is True


@pytest.mark.parametrize(
    ("raw_severity", "expected_value", "expected_blocking"),
    [
        ("8.5", 8.5, True),
        (7.0, 7.0, True),
        (6.9, 6.9, False),
        ("high", None, False),
        ("NaN", None, False),
        ("Inf", None, False),
        ("-inf", None, False),
        (True, None, False),
        (False, None, False),
        (None, None, False),
    ],
)
def test_security_severity_parsing(
    tmp_path: Path,
    raw_severity: Any,
    expected_value: float | None,
    expected_blocking: bool,
) -> None:
    sarif = _write_sarif(
        tmp_path / "sec_sev.sarif",
        _make_doc(
            _make_run(
                "semgrep",
                results=[
                    {
                        "ruleId": "sec.rule",
                        "level": "note",
                        "message": {"text": "Check severity parsing"},
                        "properties": {"security-severity": raw_severity},
                    }
                ],
            )
        ),
    )

    findings = check_sarif.parse_sarif_file(
        sarif,
        fail_level="error",
        min_security_severity=7.0,
        fail_on_tools=frozenset(),
    )
    assert len(findings) == 1
    assert findings[0].security_severity == expected_value
    assert findings[0].blocking is expected_blocking


def test_empty_runs_results_and_missing_or_malformed_fields(tmp_path: Path) -> None:
    empty_runs = _write_sarif(tmp_path / "empty_runs.sarif", {"version": "2.1.0", "runs": []})
    assert check_sarif.main([str(empty_runs), "--no-annotations"]) == 0

    no_runs = _write_sarif(tmp_path / "no_runs.sarif", {"version": "2.1.0"})
    assert check_sarif.main([str(no_runs), "--no-annotations"]) == 2

    sparse = _write_sarif(
        tmp_path / "sparse.sarif",
        _make_doc(
            "not-a-dict",  # type: ignore[arg-type]
            {
                "tool": {"driver": {"name": "semgrep", "rules": ["bad-entry"]}},
                "results": [
                    {
                        "ruleIndex": True,  # bool must never index list position 1
                        "level": "note",
                    },
                    {
                        "ruleIndex": 99,  # out of range
                        "level": "note",
                        "locations": [{}],
                    },
                    "skip-me",
                ],
            },
        ),
    )
    findings = check_sarif.parse_sarif_file(
        sparse,
        fail_level="error",
        min_security_severity=7.0,
        fail_on_tools=frozenset(),
    )
    assert len(findings) == 2
    assert all(not f.blocking for f in findings)
    assert all(f.path == "<unknown>" for f in findings)
    assert all(f.start_line == 0 for f in findings)
    assert check_sarif.main([str(sparse), "--no-annotations"]) == 0


@pytest.mark.parametrize("kind", ["informational", "pass", "notApplicable", "review", "open"])
def test_non_fail_kind_excluded_from_blocking(tmp_path: Path, kind: str) -> None:
    sarif = _write_sarif(
        tmp_path / "kind.sarif",
        _make_doc(
            _make_run(
                "gitleaks",
                results=[
                    {
                        "ruleId": "generic-finding",
                        "kind": kind,
                        "level": "error",
                        "properties": {"security-severity": 9.9},
                        "message": {"text": "Non-fail result"},
                    }
                ],
            )
        ),
    )

    findings = check_sarif.parse_sarif_file(
        sarif,
        fail_level="note",
        min_security_severity=0.0,
        fail_on_tools=frozenset({"gitleaks"}),
    )
    assert len(findings) == 1
    assert findings[0].level == "none"
    assert findings[0].active is False
    assert findings[0].blocking is False
    assert check_sarif.main([str(sarif), "--fail-on-tool", "gitleaks", "--no-annotations"]) == 0


def test_suppressions_accepted_missing_and_under_review(tmp_path: Path) -> None:
    sarif = _write_sarif(
        tmp_path / "suppressions.sarif",
        _make_doc(
            _make_run(
                "semgrep",
                results=[
                    {
                        "ruleId": "r.accepted",
                        "level": "error",
                        "suppressions": [{"kind": "inSource", "status": "accepted"}],
                        "message": {"text": "Accepted finding"},
                    },
                    {
                        "ruleId": "r.missing",
                        "level": "error",
                        "suppressions": [{"kind": "inSource"}],
                        "message": {"text": "Missing status counts as suppressed"},
                    },
                    {
                        "ruleId": "r.review",
                        "level": "error",
                        "suppressions": [{"kind": "inSource", "status": "underReview"}],
                        "message": {"text": "Still active under review"},
                    },
                ],
            )
        ),
    )

    findings = check_sarif.parse_sarif_file(
        sarif,
        fail_level="error",
        min_security_severity=7.0,
        fail_on_tools=frozenset(),
    )
    by_rule = {f.rule_id: f for f in findings}
    assert by_rule["r.accepted"].suppressed is True
    assert by_rule["r.accepted"].blocking is False
    assert by_rule["r.missing"].suppressed is True
    assert by_rule["r.missing"].blocking is False
    assert by_rule["r.review"].suppressed is False
    assert by_rule["r.review"].blocking is True
    assert check_sarif.main([str(sarif), "--no-annotations"]) == 1


def test_directory_preserving_dedup_and_tool_separation(tmp_path: Path) -> None:
    sarif = _write_sarif(
        tmp_path / "dedup.sarif",
        _make_doc(
            _make_run(
                "semgrep",
                results=[
                    {
                        "ruleId": "dup.rule",
                        "level": "error",
                        "message": {"text": "Issue"},
                        "locations": [
                            {
                                "physicalLocation": {
                                    "artifactLocation": {"uri": "src/alpha/app.py"},
                                    "region": {"startLine": 10},
                                }
                            }
                        ],
                    },
                    {
                        "ruleId": "dup.rule",
                        "level": "error",
                        "message": {"text": "Issue"},
                        "locations": [
                            {
                                "physicalLocation": {
                                    "artifactLocation": {"uri": "src/beta/app.py"},
                                    "region": {"startLine": 10},
                                }
                            }
                        ],
                    },
                    {
                        "ruleId": "fp.rule",
                        "level": "warning",
                        "partialFingerprints": {"primary": "shared-fp-1"},
                        "message": {"text": "First copy"},
                    },
                    {
                        "ruleId": "fp.rule",
                        "level": "error",
                        "fingerprints": {"alt": "shared-fp-1"},
                        "message": {"text": "Duplicate upgraded"},
                    },
                ],
            ),
            _make_run(
                "gitleaks",
                results=[
                    {
                        "ruleId": "fp.rule",
                        "level": "warning",
                        "partialFingerprints": {"primary": "shared-fp-1"},
                        "message": {"text": "Different tool same fp"},
                    }
                ],
            ),
        ),
    )

    raw = check_sarif.parse_sarif_file(
        sarif,
        fail_level="error",
        min_security_severity=7.0,
        fail_on_tools=frozenset(),
    )
    deduped = check_sarif.deduplicate_findings(raw)
    assert len(deduped) == 4
    paths = {f.path for f in deduped if f.rule_id == "dup.rule"}
    assert paths == {"src/alpha/app.py", "src/beta/app.py"}
    tools_with_fp = {(f.tool_name, f.level) for f in deduped if f.fingerprint == "shared-fp-1"}
    assert tools_with_fp == {("semgrep", "error"), ("gitleaks", "warning")}


def test_uri_normalization(tmp_path: Path) -> None:
    sarif = _write_sarif(
        tmp_path / "uris.sarif",
        _make_doc(
            _make_run(
                "semgrep",
                results=[
                    {
                        "ruleId": "u1",
                        "level": "note",
                        "locations": [
                            {
                                "physicalLocation": {
                                    "artifactLocation": {"uri": "file:///repo/./src/my%20mod.py"}
                                }
                            }
                        ],
                    },
                    {
                        "ruleId": "u2",
                        "level": "note",
                        "locations": [
                            {
                                "physicalLocation": {
                                    "artifactLocation": {"uri": "./src\\nested\\handler.py"}
                                }
                            }
                        ],
                    },
                ],
            )
        ),
    )

    findings = check_sarif.parse_sarif_file(
        sarif,
        fail_level="error",
        min_security_severity=7.0,
        fail_on_tools=frozenset(),
    )
    assert [f.path for f in findings] == ["/repo/./src/my mod.py", "src/nested/handler.py"]


def test_annotation_escaping_no_snippet_and_summary_append(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    snippet_sentinel = "DO_NOT_EMIT_SNIPPET_SENTINEL_VALUE"
    results = [
        {
            "ruleId": f"rule:{idx},id%1",
            "level": "error",
            "message": {"text": f"100% bad\r\nline {idx} " + ("x" * 220)},
            "locations": [
                {
                    "physicalLocation": {
                        "artifactLocation": {"uri": f"src/dir{idx}/file:1,2%3.py"},
                        "region": {
                            "startLine": 0 if idx == 0 else idx,
                            "snippet": {"text": snippet_sentinel},
                        },
                    }
                }
            ],
        }
        for idx in range(25)
    ]
    sarif = _write_sarif(
        tmp_path / "summary.sarif",
        _make_doc(_make_run("semgrep", results=results)),
    )
    summary_file = tmp_path / "step_summary.md"
    summary_file.write_text("# Existing Header\n", encoding="utf-8")

    rc = check_sarif.main(
        [str(sarif), "--annotations", "--summary-file", str(summary_file)]
    )
    assert rc == 1

    stdout = capsys.readouterr().out
    assert snippet_sentinel not in stdout
    lines = stdout.splitlines()
    assert len(lines) == 25
    assert lines[0].startswith("::error file=src/dir0/file%3A1%2C2%253.py,title=semgrep / rule%3A0%2Cid%251::")
    assert "line=" not in lines[0]
    assert "line=1," in lines[1]
    assert "100%25 bad line 0" in lines[0]

    # Message capped at 200 chars before annotation escaping.
    msg_part = lines[0].split("::", 2)[2]
    assert len(msg_part.replace("%25", "%")) == 200

    summary = summary_file.read_text(encoding="utf-8")
    assert summary.startswith("# Existing Header\n## SARIF Security Gate: FAIL")
    assert snippet_sentinel not in summary
    assert "**Total (deduplicated):** 25" in summary
    assert "showing up to 20 of 25" in summary
    assert summary.count("`src/dir") == 20


@pytest.mark.parametrize(
    "bad_content",
    [
        "{not valid json",
        json.dumps(["root", "is", "list"]),
        json.dumps({"version": "2.1.0", "runs": {"not": "list"}}),
    ],
)
def test_invalid_sarif_returns_exit_2(tmp_path: Path, bad_content: str) -> None:
    bad_file = tmp_path / "bad.sarif"
    bad_file.write_text(bad_content, encoding="utf-8")
    assert check_sarif.main([str(bad_file), "--no-annotations"]) == 2


def test_missing_file_returns_exit_2_via_cli(tmp_path: Path) -> None:
    missing = tmp_path / "does_not_exist.sarif"
    proc = subprocess.run(
        [sys.executable, "scripts/check_sarif.py", str(missing), "--no-annotations"],
        check=False,
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 2
    assert "ERROR:" in proc.stderr


def test_multi_file_aggregation_and_fail_on_tool(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    semgrep_file = _write_sarif(
        tmp_path / "semgrep.sarif",
        _make_doc(
            _make_run(
                "semgrep",
                results=[
                    {
                        "ruleId": "py.style",
                        "level": "warning",
                        "message": {"text": "Minor warning"},
                        "locations": [{"physicalLocation": {"artifactLocation": {"uri": "src/a.py"}}}],
                    }
                ],
            )
        ),
    )
    gitleaks_file = _write_sarif(
        tmp_path / "gitleaks.sarif",
        _make_doc(
            _make_run(
                "gitleaks",
                results=[
                    {
                        "ruleId": "generic-placeholder-rule",
                        "level": "note",
                        "message": {"text": "REDACTED finding"},
                        "locations": [
                            {
                                "physicalLocation": {
                                    "artifactLocation": {"uri": "config/demo.txt"},
                                    "region": {"startLine": 3},
                                }
                            }
                        ],
                    }
                ],
            )
        ),
    )

    assert check_sarif.main([str(semgrep_file), str(gitleaks_file), "--no-annotations"]) == 0
    _ = capsys.readouterr()

    assert (
        check_sarif.main(
            [str(semgrep_file), str(gitleaks_file), "--fail-on-tool", "GitLeaks", "--no-annotations"]
        )
        == 1
    )
    summary = capsys.readouterr().out
    assert "| gitleaks | 0 | 0 | 1 | 0 | 0 | 1 |" in summary
    assert "| semgrep | 0 | 1 | 0 | 0 | 0 | 0 |" in summary
