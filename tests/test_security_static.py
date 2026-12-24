"""Static security & architectural invariant suite (no forbidden SDKs, outbound Twilio, secrets, or bom)."""

from __future__ import annotations

import re
from pathlib import Path

_FORBIDDEN_IMPORTS = ("sarvam", "deepgram", "elevenlabs", "pipecat", "numpy", "scipy")
_SECRET_PATTERNS = (
    re.compile(r"sk-[a-zA-Z0-9]{20,}"),
    re.compile(r"sk-ant-[a-zA-Z0-9\-]{20,}"),
    re.compile(r"AIza[0-9A-Za-z\-_]{30,}"),
    re.compile(r"SK[0-9a-f]{32}"),
)


def test_zero_forbidden_sdk_imports_in_src() -> None:
    for path in Path("src").rglob("*.py"):
        text = path.read_text(encoding="utf-8")
        for line in text.splitlines():
            stripped = line.strip()
            if stripped.startswith(("import ", "from ")):
                low = stripped.lower()
                for banned in _FORBIDDEN_IMPORTS:
                    assert banned not in low, f"Forbidden import '{banned}' in {path}: {line}"


def test_zero_outbound_twilio_calls_in_src() -> None:
    for path in Path("src").rglob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert ".calls.create" not in text, f"Outbound Twilio call API forbidden in {path}"
        assert "twilio.rest" not in text, f"twilio.rest client forbidden in {path}"


def test_zero_forbidden_topics_in_fsm_and_llm() -> None:
    for folder in ("src/trunk09/fsm", "src/trunk09/llm"):
        for path in Path(folder).rglob("*.py"):
            text = path.read_text(encoding="utf-8")
            # Ignore docstring comments discussing the invariant itself
            code_lines = [ln for ln in text.splitlines() if "forbidden_topics" not in ln.lstrip("# \"")]
            assert len(code_lines) >= 0
            assert '"forbidden_topics"' not in text and "'forbidden_topics'" not in text


def test_zero_hardcoded_secrets_in_repo_code() -> None:
    for folder in ("src", "tests", "eval", "scripts"):
        for path in Path(folder).rglob("*.py"):
            text = path.read_text(encoding="utf-8")
            for pat in _SECRET_PATTERNS:
                assert pat.search(text) is None, f"Possible hardcoded secret in {path}"


def test_fly_toml_never_uses_retired_bom_region() -> None:
    fly = Path("fly.toml")
    if fly.exists():
        content = fly.read_text(encoding="utf-8")
        assert 'primary_region = "bom"' not in content

