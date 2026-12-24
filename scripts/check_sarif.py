#!/usr/bin/env python3
"""Zero-dependency SARIF 2.1.0 CI gate, annotation emitter, and summary generator.

Exit codes (fail-closed):
    0: All input files valid, zero active blocking findings.
    1: At least one active blocking finding.
    2: Invalid input (missing file, malformed JSON, unexpected schema, bad CLI args).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
from collections import Counter, defaultdict
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import unquote

ACCEPTED_LEVELS = frozenset({"error", "warning", "note", "none"})
LEVEL_RANK: dict[str, int] = {"none": 0, "note": 1, "warning": 2, "error": 3}
MAX_MESSAGE_LENGTH = 200
MAX_SUMMARY_RULES = 20
MAX_SUMMARY_FINDINGS = 20


@dataclass(frozen=True)
class Finding:
    tool_name: str
    rule_id: str
    level: str
    kind: str
    suppressed: bool
    security_severity: float | None
    path: str
    start_line: int
    message: str
    fingerprint: str
    blocking: bool

    @property
    def active(self) -> bool:
        return self.kind == "fail" and not self.suppressed


class SarifInputError(Exception):
    """Raised when a SARIF file cannot be read or violates the expected top-level shape."""


def safe_get(obj: Any, *keys: Any, default: Any = None) -> Any:
    """Safely traverse nested dicts and lists, rejecting bool list indices."""
    current = obj
    for key in keys:
        if current is None:
            return default
        if isinstance(current, dict):
            if key not in current:
                return default
            current = current[key]
        elif isinstance(current, list):
            if isinstance(key, bool) or not isinstance(key, int):
                return default
            if key < 0 or key >= len(current):
                return default
            current = current[key]
        else:
            return default
    return current


def _parse_security_severity(value: Any) -> float | None:
    """Parse a finite float security-severity value, rejecting bool, None, NaN, and Inf."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        parsed = float(value)
    elif isinstance(value, str):
        text = value.strip()
        if not text:
            return None
        try:
            parsed = float(text)
        except ValueError:
            return None
    else:
        return None
    return parsed if math.isfinite(parsed) else None


def _normalize_level(value: Any) -> str | None:
    if isinstance(value, str):
        low = value.strip().lower()
        if low in ACCEPTED_LEVELS:
            return low
    return None


def _normalize_path(raw_uri: Any) -> str:
    if not isinstance(raw_uri, str) or not raw_uri.strip():
        return "<unknown>"
    uri = raw_uri.strip()
    if uri.lower().startswith("file://"):
        uri = uri[7:]
        if uri.lower().startswith("localhost/"):
            uri = uri[9:]
    decoded = unquote(uri).replace("\\", "/")
    while decoded.startswith("./"):
        decoded = decoded[2:]
    return decoded or "<unknown>"


def _normalize_line(raw_line: Any) -> int:
    if isinstance(raw_line, bool) or not isinstance(raw_line, int):
        return 0
    return raw_line if raw_line > 0 else 0


def _normalize_message(result: dict[str, Any]) -> str:
    raw = safe_get(result, "message", "text")
    if not isinstance(raw, str) or not raw.strip():
        raw = safe_get(result, "message", "markdown")
    if not isinstance(raw, str):
        return ""
    collapsed = " ".join(raw.replace("\r", " ").replace("\n", " ").split())
    return collapsed[:MAX_MESSAGE_LENGTH]


def _is_suppressed(result: dict[str, Any]) -> bool:
    suppressions = result.get("suppressions")
    if not isinstance(suppressions, list):
        return False
    for entry in suppressions:
        if not isinstance(entry, dict):
            continue
        if "status" not in entry or entry["status"] is None or entry["status"] == "accepted":
            return True
    return False


def _index_rules(run: dict[str, Any]) -> tuple[list[dict[str, Any] | None], dict[str, dict[str, Any]]]:
    raw_rules = safe_get(run, "tool", "driver", "rules")
    if not isinstance(raw_rules, list):
        return [], {}
    rules_by_index: list[dict[str, Any] | None] = []
    rules_by_id: dict[str, dict[str, Any]] = {}
    for entry in raw_rules:
        if isinstance(entry, dict):
            rules_by_index.append(entry)
            rule_id = entry.get("id")
            if isinstance(rule_id, str) and rule_id:
                rules_by_id.setdefault(rule_id, entry)
        else:
            rules_by_index.append(None)
    return rules_by_index, rules_by_id


def _lookup_rule(
    result: dict[str, Any],
    rules_by_index: list[dict[str, Any] | None],
    rules_by_id: dict[str, dict[str, Any]],
) -> dict[str, Any] | None:
    rule_idx = result.get("ruleIndex")
    if (
        not isinstance(rule_idx, bool)
        and isinstance(rule_idx, int)
        and 0 <= rule_idx < len(rules_by_index)
    ):
        matched = rules_by_index[rule_idx]
        if matched is not None:
            return matched
    rule_id = result.get("ruleId")
    if isinstance(rule_id, str) and rule_id:
        return rules_by_id.get(rule_id)
    return None


def _extract_fingerprint(
    result: dict[str, Any],
    tool_name: str,
    rule_id: str,
    path: str,
    start_line: int,
    message: str,
) -> str:
    for field in ("partialFingerprints", "fingerprints"):
        mapping = result.get(field)
        if isinstance(mapping, dict):
            for key in sorted(mapping):
                val = mapping[key]
                if isinstance(val, str) and val.strip():
                    return val.strip()
    digest_input = f"{tool_name}|{rule_id}|{path}|{start_line}|{message[:50]}"
    return hashlib.sha256(digest_input.encode("utf-8")).hexdigest()[:16]


def _resolve_security_severity(
    result: dict[str, Any],
    rule: dict[str, Any] | None,
) -> float | None:
    result_raw = safe_get(result, "properties", "security-severity")
    if result_raw is not None:
        return _parse_security_severity(result_raw)
    if rule is not None:
        return _parse_security_severity(safe_get(rule, "properties", "security-severity"))
    return None


def _is_blocking(
    *,
    active: bool,
    level: str,
    security_severity: float | None,
    tool_name: str,
    fail_level: str,
    min_security_severity: float,
    fail_on_tools: frozenset[str],
) -> bool:
    if not active:
        return False
    if LEVEL_RANK.get(level, 0) >= LEVEL_RANK[fail_level]:
        return True
    if security_severity is not None and security_severity >= min_security_severity:
        return True
    return tool_name.lower() in fail_on_tools


def parse_sarif_file(
    path: Path,
    *,
    fail_level: str,
    min_security_severity: float,
    fail_on_tools: frozenset[str],
) -> list[Finding]:
    """Read and parse a single SARIF JSON document into normalized findings."""
    try:
        raw_text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise SarifInputError(f"Unable to read SARIF file '{path}': {exc}") from exc

    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise SarifInputError(f"Invalid JSON in SARIF file '{path}': {exc}") from exc

    if not isinstance(data, dict):
        raise SarifInputError(f"SARIF root in '{path}' must be a JSON object.")

    if "runs" not in data:
        raise SarifInputError(f"SARIF document in '{path}' is missing required 'runs' field.")
    runs = data["runs"]
    if not isinstance(runs, list):
        raise SarifInputError(f"SARIF 'runs' field in '{path}' must be a list.")

    findings: list[Finding] = []
    for run in runs:
        if not isinstance(run, dict):
            continue
        raw_tool_name = safe_get(run, "tool", "driver", "name")
        tool_name = (
            raw_tool_name.strip()
            if isinstance(raw_tool_name, str) and raw_tool_name.strip()
            else "unknown"
        )
        rules_by_index, rules_by_id = _index_rules(run)
        results = run.get("results")
        if not isinstance(results, list):
            continue

        for result in results:
            if not isinstance(result, dict):
                continue
            rule = _lookup_rule(result, rules_by_index, rules_by_id)

            raw_kind = result.get("kind")
            if raw_kind is None or raw_kind == "":
                kind = "fail"
            elif isinstance(raw_kind, str):
                kind = raw_kind
            else:
                kind = str(raw_kind)

            suppressed = _is_suppressed(result)
            if kind != "fail":
                level = "none"
            else:
                level = (
                    _normalize_level(result.get("level"))
                    or _normalize_level(safe_get(rule, "defaultConfiguration", "level"))
                    or "warning"
                )

            security_severity = _resolve_security_severity(result, rule)

            raw_rule_id = result.get("ruleId")
            rule_id = (
                raw_rule_id.strip()
                if isinstance(raw_rule_id, str) and raw_rule_id.strip()
                else ""
            )
            if not rule_id:
                fallback_id = safe_get(rule, "id")
                rule_id = (
                    fallback_id.strip()
                    if isinstance(fallback_id, str) and fallback_id.strip()
                    else "unknown"
                )

            norm_path = _normalize_path(
                safe_get(result, "locations", 0, "physicalLocation", "artifactLocation", "uri")
            )
            start_line = _normalize_line(
                safe_get(result, "locations", 0, "physicalLocation", "region", "startLine")
            )
            message = _normalize_message(result)
            fingerprint = _extract_fingerprint(
                result,
                tool_name,
                rule_id,
                norm_path,
                start_line,
                message,
            )
            active = kind == "fail" and not suppressed
            blocking = _is_blocking(
                active=active,
                level=level,
                security_severity=security_severity,
                tool_name=tool_name,
                fail_level=fail_level,
                min_security_severity=min_security_severity,
                fail_on_tools=fail_on_tools,
            )
            findings.append(
                Finding(
                    tool_name=tool_name,
                    rule_id=rule_id,
                    level=level,
                    kind=kind,
                    suppressed=suppressed,
                    security_severity=security_severity,
                    path=norm_path,
                    start_line=start_line,
                    message=message,
                    fingerprint=fingerprint,
                    blocking=blocking,
                )
            )
    return findings


def deduplicate_findings(findings: Sequence[Finding]) -> list[Finding]:
    """Deduplicate findings by (tool_name, fingerprint), preferring active/higher-severity entries."""
    by_key: dict[tuple[str, str], Finding] = {}
    for finding in findings:
        key = (finding.tool_name, finding.fingerprint)
        existing = by_key.get(key)
        if existing is None:
            by_key[key] = finding
            continue
        # Fail-closed tie-break: keep blocking/active/higher-severity duplicate.
        new_priority = (finding.blocking, finding.active, LEVEL_RANK.get(finding.level, 0))
        old_priority = (existing.blocking, existing.active, LEVEL_RANK.get(existing.level, 0))
        if new_priority > old_priority:
            by_key[key] = finding
    return list(by_key.values())


def _escape_annotation_property(value: str) -> str:
    return (
        value.replace("%", "%25")
        .replace("\r", "%0D")
        .replace("\n", "%0A")
        .replace(":", "%3A")
        .replace(",", "%2C")
    )


def _escape_annotation_message(value: str) -> str:
    return value.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")


def format_annotation(finding: Finding) -> str | None:
    """Format a GitHub Actions workflow command for an active blocking or warning finding."""
    if not finding.active:
        return None
    if finding.blocking or finding.level == "error":
        cmd = "error"
    elif finding.level == "warning":
        cmd = "warning"
    else:
        return None

    props = [f"file={_escape_annotation_property(finding.path)}"]
    if finding.start_line > 0:
        props.append(f"line={finding.start_line}")
    props.append(f"title={_escape_annotation_property(f'{finding.tool_name} / {finding.rule_id}')}")
    body = _escape_annotation_message(finding.message or f"{finding.tool_name} / {finding.rule_id}")
    return f"::{cmd} {','.join(props)}::{body}"


def _md_cell(value: str) -> str:
    return value.replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def build_summary_markdown(findings: Sequence[Finding], *, blocking_count: int) -> str:
    """Render a compact Markdown summary without emitting source code snippets."""
    total = len(findings)
    active_count = sum(1 for f in findings if f.active)
    suppressed_count = total - active_count
    status = "FAIL" if blocking_count > 0 else "PASS"

    lines: list[str] = [
        f"## SARIF Security Gate: {status}",
        "",
        (
            f"- **Total (deduplicated):** {total}  \n"
            f"- **Active:** {active_count}  \n"
            f"- **Suppressed / non-fail:** {suppressed_count}  \n"
            f"- **Blocking:** {blocking_count}"
        ),
        "",
    ]

    if not findings:
        lines.append("No findings reported.")
        lines.append("")
        return "\n".join(lines)

    tool_stats: dict[str, Counter[str]] = defaultdict(Counter)
    rule_counts: Counter[tuple[str, str]] = Counter()
    for finding in findings:
        stats = tool_stats[finding.tool_name]
        stats[finding.level] += 1
        if not finding.active:
            stats["suppressed"] += 1
        if finding.blocking:
            stats["blocking"] += 1
        rule_counts[(finding.tool_name, finding.rule_id)] += 1

    lines.extend(
        [
            "### Findings by Tool & Severity",
            "",
            "| Tool | Error | Warning | Note | None | Suppressed/Non-fail | Blocking |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for tool_name in sorted(tool_stats):
        stats = tool_stats[tool_name]
        lines.append(
            f"| {_md_cell(tool_name)} | {stats['error']} | {stats['warning']} | "
            f"{stats['note']} | {stats['none']} | {stats['suppressed']} | {stats['blocking']} |"
        )
    lines.append("")

    lines.extend(
        [
            "### Top Rules",
            "",
            "| Tool | Rule ID | Count |",
            "| --- | --- | ---: |",
        ]
    )
    top_rules = sorted(rule_counts.items(), key=lambda item: (-item[1], item[0][0], item[0][1]))[
        :MAX_SUMMARY_RULES
    ]
    for (tool_name, rule_id), count in top_rules:
        lines.append(f"| {_md_cell(tool_name)} | {_md_cell(rule_id)} | {count} |")
    lines.append("")

    blocking_findings = [f for f in findings if f.blocking]
    if blocking_findings:
        lines.extend(
            [
                f"### Blocking Findings (showing up to {MAX_SUMMARY_FINDINGS} of {len(blocking_findings)})",
                "",
                "| Location | Tool / Rule | Level | Sec-Sev | Message |",
                "| --- | --- | --- | ---: | --- |",
            ]
        )
        for finding in blocking_findings[:MAX_SUMMARY_FINDINGS]:
            location = f"{finding.path}:{finding.start_line}" if finding.start_line > 0 else finding.path
            sev = f"{finding.security_severity:.1f}" if finding.security_severity is not None else "-"
            lines.append(
                f"| `{_md_cell(location)}` | {_md_cell(f'{finding.tool_name} / {finding.rule_id}')} | "
                f"{finding.level} | {sev} | {_md_cell(finding.message)} |"
            )
        lines.append("")

    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Gate CI on SARIF 2.1.0 security scan results (zero dependencies)."
    )
    parser.add_argument("sarif_files", nargs="+", help="Paths to SARIF 2.1.0 JSON files.")
    parser.add_argument(
        "--fail-level",
        choices=("error", "warning", "note"),
        default="error",
        help="Minimum SARIF level that blocks CI (default: error).",
    )
    parser.add_argument(
        "--min-security-severity",
        type=float,
        default=7.0,
        help="Minimum numeric security-severity that blocks CI (default: 7.0).",
    )
    parser.add_argument(
        "--fail-on-tool",
        action="append",
        default=[],
        metavar="NAME",
        help="Tool name whose active findings always block CI (repeatable, case-insensitive).",
    )
    parser.add_argument(
        "--summary-file",
        default=os.environ.get("GITHUB_STEP_SUMMARY"),
        metavar="PATH",
        help="Append Markdown summary to PATH (defaults to $GITHUB_STEP_SUMMARY, else stdout).",
    )
    parser.add_argument(
        "--annotations",
        action=argparse.BooleanOptionalAction,
        default=os.environ.get("GITHUB_ACTIONS") == "true",
        help="Emit GitHub Actions workflow command annotations (default: on in GITHUB_ACTIONS).",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if not math.isfinite(args.min_security_severity):
        print(
            f"ERROR: --min-security-severity must be a finite number, got {args.min_security_severity!r}.",
            file=sys.stderr,
        )
        return 2

    fail_on_tools = frozenset(name.strip().lower() for name in args.fail_on_tool if name.strip())

    raw_findings: list[Finding] = []
    for raw_path in args.sarif_files:
        try:
            raw_findings.extend(
                parse_sarif_file(
                    Path(raw_path),
                    fail_level=args.fail_level,
                    min_security_severity=args.min_security_severity,
                    fail_on_tools=fail_on_tools,
                )
            )
        except SarifInputError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2

    findings = deduplicate_findings(raw_findings)
    blocking_count = sum(1 for finding in findings if finding.blocking)

    if args.annotations:
        for finding in findings:
            annotation = format_annotation(finding)
            if annotation is not None:
                print(annotation)

    summary = build_summary_markdown(findings, blocking_count=blocking_count)
    if args.summary_file:
        summary_path = Path(args.summary_file)
        try:
            summary_path.parent.mkdir(parents=True, exist_ok=True)
            with summary_path.open("a", encoding="utf-8") as handle:
                handle.write(summary)
                if not summary.endswith("\n"):
                    handle.write("\n")
        except OSError as exc:
            print(f"ERROR: Unable to write summary file '{summary_path}': {exc}", file=sys.stderr)
            return 2
    else:
        print(summary, end="")

    return 1 if blocking_count > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
