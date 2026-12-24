"""Shared pytest fixtures for TRUNK 09."""

from __future__ import annotations

import pytest

from trunk09.config import AppSettings
from trunk09.security import hash_call_sid, hash_caller
from trunk09.types import CallerHash, CallSidHash

TEST_PEPPER = "test-hmac-pepper-with-plenty-of-entropy-123456"
TEST_JWT_SECRET = "test-jwt-secret-with-plenty-of-entropy-123456"
TEST_TWILIO_TOKEN = "test-twilio-auth-token-0123456789abcdef"
TEST_METRICS_TOKEN = "test-metrics-bearer-token-0123456789"
TEST_PUBLIC_URL = "https://trunk09.example.test"


@pytest.fixture
def test_settings() -> AppSettings:
    return AppSettings(
        env="dev",
        public_base_url=TEST_PUBLIC_URL,
        twilio_auth_token=TEST_TWILIO_TOKEN,
        jwt_secret=TEST_JWT_SECRET,
        caller_hmac_pepper=TEST_PEPPER,
        metrics_bearer_token=TEST_METRICS_TOKEN,
        canary_tokens="CANARY_SECRET_4912_BETA,CANARY_CULPRIT_RAO_X9",
        llm_primary_provider="openai",
        llm_primary_model="gpt-4.1-mini",
        openai_api_key="test-openai-key",
    )


@pytest.fixture
def sample_caller_hash() -> CallerHash:
    return hash_caller(TEST_PEPPER, "+14155550199")


@pytest.fixture
def sample_call_sid_hash() -> CallSidHash:
    return hash_call_sid(TEST_PEPPER, "CA0123456789abcdef0123456789abcdef")

