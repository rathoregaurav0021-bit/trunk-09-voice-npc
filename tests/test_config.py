"""Tests for typed application configuration."""

from decimal import Decimal
from pathlib import Path

import pytest
from pydantic import ValidationError

from trunk09.config import AppSettings
from trunk09.types import ProviderKind


def test_default_caps_and_region() -> None:
    cfg = AppSettings()
    assert cfg.max_concurrent_calls == 15
    assert cfg.max_call_duration_sec == 240
    assert cfg.max_calls_per_hour_per_caller == 5
    assert cfg.max_calls_per_day_per_caller == 15
    assert cfg.daily_spend_cap_usd == Decimal("1.50")
    assert cfg.fly_region == "iad"


def test_rejects_retired_bom_region() -> None:
    with pytest.raises(ValidationError, match="bom"):
        AppSettings(fly_region="bom")


def test_rejects_http_or_trailing_slash_base_url() -> None:
    with pytest.raises(ValidationError, match="https://"):
        AppSettings(public_base_url="http://example.com")
    with pytest.raises(ValidationError, match="trailing slash"):
        AppSettings(public_base_url="https://example.com/")


def test_prod_rejects_dev_placeholder_secrets() -> None:
    with pytest.raises(ValidationError, match="staging/prod"):
        AppSettings(env="prod")


def test_dev_env_on_public_url_rejects_dev_placeholder_secrets() -> None:
    with pytest.raises(ValidationError, match="public URL"):
        AppSettings(env="dev", public_base_url="https://trunk09.fly.dev")


def test_dev_env_on_localhost_allows_dev_placeholder_secrets() -> None:
    assert AppSettings(env="dev", public_base_url="https://localhost:8080").env == "dev"


def test_dev_env_on_ngrok_tunnel_allows_dev_placeholder_secrets() -> None:
    url = "https://abcd-1234.ngrok-free.app"
    assert AppSettings(env="dev", public_base_url=url).env == "dev"


@pytest.mark.parametrize(
    ("field", "placeholder"),
    [
        ("jwt_secret", "replace-with-random-32-plus-char-jwt-secret"),
        ("caller_hmac_pepper", "replace-with-random-32-plus-char-hmac-pepper"),
        ("metrics_bearer_token", "replace-with-random-32-plus-char-metrics-token"),
        ("twilio_auth_token", "replace-with-twilio-auth-token"),
    ],
)
def test_public_url_rejects_env_example_placeholder_secrets(
    field: str,
    placeholder: str,
) -> None:
    kwargs: dict[str, object] = {
        "env": "dev",
        "public_base_url": "https://trunk09.fly.dev",
        "jwt_secret": "test-jwt-secret-with-plenty-of-entropy-123456",
        "caller_hmac_pepper": "test-hmac-pepper-with-plenty-of-entropy-123456",
        "metrics_bearer_token": "test-metrics-bearer-token-0123456789",
        "twilio_auth_token": "test-twilio-auth-token-0123456789abcdef",
    }
    kwargs[field] = placeholder
    with pytest.raises(ValidationError, match="public URL"):
        AppSettings(**kwargs)


def test_fallback_chain_parsing() -> None:
    cfg = AppSettings(
        llm_fallback_chain="google_gemini:gemini-2.5-flash-lite, anthropic:claude-haiku-4-5"
    )
    assert cfg.parsed_fallback_chain() == (
        (ProviderKind.GOOGLE_GEMINI, "gemini-2.5-flash-lite"),
        (ProviderKind.ANTHROPIC, "claude-haiku-4-5"),
    )


def test_fallback_chain_rejects_malformed() -> None:
    with pytest.raises(ValidationError, match="provider:model"):
        AppSettings(llm_fallback_chain="openai-gpt-4.1-mini")


def test_blank_optional_base_urls_coerce_to_none() -> None:
    cfg = AppSettings(
        _env_file=None,
        openai_base_url="",
        openai_compat_base_url="   ",
    )
    assert cfg.openai_base_url is None
    assert cfg.openai_compat_base_url is None


def test_env_example_has_zero_external_speech_api_keys() -> None:
    content = Path(".env.example").read_text(encoding="utf-8")
    for forbidden in ("SARVAM_API_KEY", "DEEPGRAM_API_KEY", "ELEVENLABS_API_KEY"):
        assert forbidden not in content

