"""Typed environment configuration for TRUNK 09."""

from decimal import Decimal
from functools import lru_cache
from typing import Literal
from urllib.parse import urlparse

from pydantic import AnyHttpUrl, Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from trunk09.types import ProviderKind

_DEV_SECRET_PREFIXES = ("dev-", "replace-with-")
_LOCAL_HOSTS = frozenset({"localhost", "127.0.0.1", "0.0.0.0", "::1"})
_TUNNEL_SUFFIXES = (
    ".ngrok-free.app",
    ".ngrok-free.dev",
    ".ngrok.io",
    ".ngrok.app",
    ".trycloudflare.com",
    ".loca.lt",
)


def is_public_url(url: str) -> bool:
    """True when the base URL is somewhere a stranger could actually reach."""
    host = (urlparse(url).hostname or "").lower()
    if not host:
        return True
    if host in _LOCAL_HOSTS:
        return False
    return not host.endswith(_TUNNEL_SUFFIXES)


class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", frozen=True)

    # Core runtime & kill switch
    env: Literal["dev", "staging", "prod"] = "dev"
    public_base_url: str = "https://localhost:8080"
    maintenance_mode: bool = False
    transport_mode: Literal["conversation_relay"] = "conversation_relay"
    fly_region: str = "iad"
    metrics_bearer_token: SecretStr = SecretStr("dev-metrics-token-change-in-production-0000")

    # Twilio (signature verification + ConversationRelay XML attributes only)
    twilio_auth_token: SecretStr = SecretStr("dev-twilio-auth-token")
    twilio_voice_en_in: str = "mCQMfsqGDT6IDkEKR20a-v4-0.35_0.8"
    twilio_voice_hi_in: str = "IvLWq57RKibBrqZGpQrC-v4-0.35_0.8"
    twilio_voice_multi: str = "ygiXC2Oa1BiHksD3WkJZ-v4-0.35_0.8"
    twilio_voice_en_us: str = "UgBBYS2sOqTuMpoF3BR0"
    elevenlabs_text_normalization: Literal["on", "off"] = "on"
    relay_turn_min_silence_ms: int = Field(default=300, ge=100, le=2000)
    relay_eot_threshold: float = Field(default=0.8, ge=0.5, le=0.9)
    relay_speech_timeout_ms: int = Field(default=2000, ge=600, le=5000)
    initial_silence_timeout_sec: int = Field(default=12, ge=5, le=30)

    # Security & crypto
    jwt_secret: SecretStr = SecretStr("dev-jwt-secret-must-be-at-least-32-chars!!")
    jwt_ttl_sec: int = Field(default=60, ge=15, le=120)
    caller_hmac_pepper: SecretStr = SecretStr("dev-hmac-pepper-must-be-at-least-32-chars!")
    canary_tokens: str = ""  # Comma-separated exact serialization-bug tripwire tokens

    # Admission & spend circuit breakers
    max_concurrent_calls: int = Field(default=15, ge=1, le=100)
    max_call_duration_sec: int = Field(default=240, ge=30, le=600)
    max_calls_per_hour_per_caller: int = Field(default=5, ge=1, le=50)
    max_calls_per_day_per_caller: int = Field(default=15, ge=1, le=100)
    daily_spend_cap_usd: Decimal = Field(default=Decimal("1.50"), gt=Decimal("0"))

    # Database (Neon Postgres Free; blank falls back to bounded in-memory store)
    database_url: SecretStr | None = None
    db_pool_min: int = Field(default=1, ge=1, le=10)
    db_pool_max: int = Field(default=5, ge=1, le=20)
    retention_days: int = Field(default=30, ge=1, le=365)

    # Unified All-LLM Router
    llm_primary_provider: ProviderKind = ProviderKind.OPENAI
    llm_primary_model: str = "gpt-4.1-mini"
    llm_fallback_chain: str = ""  # e.g. "google_gemini:gemini-2.5-flash-lite,anthropic:claude-haiku-4-5"
    llm_ttft_timeout_ms: int = Field(default=2500, ge=500, le=10000)
    llm_max_retries: int = Field(default=1, ge=0, le=2)
    llm_max_output_tokens: int = Field(default=96, ge=16, le=256)
    llm_temperature: float = Field(default=0.65, ge=0.0, le=1.2)

    openai_api_key: SecretStr | None = None
    openai_base_url: AnyHttpUrl | None = None
    gemini_api_key: SecretStr | None = None
    anthropic_api_key: SecretStr | None = None
    openai_compat_api_key: SecretStr | None = None
    openai_compat_base_url: AnyHttpUrl | None = None

    @field_validator("openai_base_url", "openai_compat_base_url", mode="before")
    @classmethod
    def coerce_blank_url_to_none(cls, value: object) -> object:
        if isinstance(value, str) and not value.strip():
            return None
        return value

    @field_validator("public_base_url")
    @classmethod
    def validate_public_base_url(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped.startswith("https://") or stripped.endswith("/"):
            raise ValueError("PUBLIC_BASE_URL must start with https:// and have no trailing slash")
        return stripped

    @field_validator("fly_region")
    @classmethod
    def validate_fly_region(cls, value: str) -> str:
        region = value.strip().lower()
        if region == "bom":
            raise ValueError("Fly.io region 'bom' is retired; use 'iad' or 'sin'")
        return region

    @model_validator(mode="after")
    def validate_invariants(self) -> "AppSettings":
        if self.relay_speech_timeout_ms < self.relay_turn_min_silence_ms + 300:
            raise ValueError("relay_speech_timeout_ms must be >= relay_turn_min_silence_ms + 300")
        if self.db_pool_max < self.db_pool_min:
            raise ValueError("db_pool_max must be >= db_pool_min")
        if len(self.jwt_secret.get_secret_value()) < 32:
            raise ValueError("JWT_SECRET must be >= 32 characters")
        if len(self.caller_hmac_pepper.get_secret_value()) < 32:
            raise ValueError("CALLER_HMAC_PEPPER must be >= 32 characters")
        if self.env in {"staging", "prod"} or is_public_url(self.public_base_url):
            if self.jwt_secret.get_secret_value().startswith(_DEV_SECRET_PREFIXES):
                raise ValueError("JWT_SECRET must be overridden in staging/prod or on a public URL")
            if self.caller_hmac_pepper.get_secret_value().startswith(_DEV_SECRET_PREFIXES):
                raise ValueError(
                    "CALLER_HMAC_PEPPER must be overridden in staging/prod or on a public URL"
                )
            if self.metrics_bearer_token.get_secret_value().startswith(_DEV_SECRET_PREFIXES):
                raise ValueError(
                    "METRICS_BEARER_TOKEN must be overridden in staging/prod or on a public URL"
                )
            if len(self.metrics_bearer_token.get_secret_value()) < 32:
                raise ValueError(
                    "METRICS_BEARER_TOKEN must be >= 32 characters in staging/prod or on a public URL"
                )
            if self.twilio_auth_token.get_secret_value().startswith(_DEV_SECRET_PREFIXES):
                raise ValueError(
                    "TWILIO_AUTH_TOKEN must be overridden in staging/prod or on a public URL"
                )
        # Validate fallback chain entries eagerly
        self.parsed_fallback_chain()
        return self

    def parsed_canary_tokens(self) -> tuple[str, ...]:
        return tuple(tok.strip() for tok in self.canary_tokens.split(",") if tok.strip())

    def parsed_fallback_chain(self) -> tuple[tuple[ProviderKind, str], ...]:
        raw = self.llm_fallback_chain.strip()
        if not raw:
            return ()
        items: list[tuple[ProviderKind, str]] = []
        for entry in raw.split(","):
            part = entry.strip()
            if not part:
                continue
            if ":" not in part:
                raise ValueError(f"Invalid LLM_FALLBACK_CHAIN entry '{part}'; expected provider:model")
            provider_str, model = part.split(":", 1)
            provider = ProviderKind(provider_str.strip())
            model_name = model.strip()
            if not model_name:
                raise ValueError(f"Empty model in LLM_FALLBACK_CHAIN entry '{part}'")
            items.append((provider, model_name))
        return tuple(items)

    def api_key_for(self, provider: ProviderKind) -> str | None:
        secret = {
            ProviderKind.OPENAI: self.openai_api_key,
            ProviderKind.GOOGLE_GEMINI: self.gemini_api_key,
            ProviderKind.ANTHROPIC: self.anthropic_api_key,
            ProviderKind.OPENAI_COMPATIBLE: self.openai_compat_api_key,
        }[provider]
        return secret.get_secret_value() if secret is not None else None


@lru_cache(maxsize=1)
def get_settings() -> AppSettings:
    """Return cached application settings loaded from environment."""
    return AppSettings()

