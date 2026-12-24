"""HMAC caller hashing, Twilio HTTP/WS signature checks, and HS256 JWT mint/verify."""

from __future__ import annotations

import hashlib
import hmac
import re
import time
import uuid
from urllib.parse import urlencode

import jwt
from pydantic import BaseModel, ConfigDict
from twilio.request_validator import RequestValidator

from trunk09.errors import ErrorCode, Trunk09Error
from trunk09.types import CallerHash, CallSidHash, Jti

_E164_CLEAN_RE = re.compile(r"[\s\-()]+")
_E164_VALID_RE = re.compile(r"^\+[1-9][0-9]{6,14}$")
_JWT_ISSUER = "trunk09"


class AuthJWTClaims(BaseModel):
    model_config = ConfigDict(frozen=True)

    jti: str
    call_sid_hash: str
    iat: int
    exp: int
    iss: str = _JWT_ISSUER


def canonical_e164(raw: str) -> str:
    """Normalize and validate an E.164 phone number string."""
    cleaned = _E164_CLEAN_RE.sub("", raw.strip())
    if not _E164_VALID_RE.match(cleaned):
        raise Trunk09Error(
            ErrorCode.VALIDATION_ERROR,
            "Invalid E.164 caller identifier",
            http_status=422,
        )
    return cleaned


def hash_caller(pepper: str, raw_e164: str) -> CallerHash:
    """Return lowercase 64-hex HMAC-SHA256 hash of a canonical E.164 phone number."""
    normalized = canonical_e164(raw_e164)
    digest = hmac.new(pepper.encode("utf-8"), normalized.encode("utf-8"), hashlib.sha256).hexdigest()
    return CallerHash(digest)


def hash_call_sid(pepper: str, raw_call_sid: str) -> CallSidHash:
    """Return lowercase 64-hex HMAC-SHA256 hash of a Twilio CallSid."""
    value = raw_call_sid.strip()
    if not value:
        raise Trunk09Error(
            ErrorCode.VALIDATION_ERROR,
            "Empty CallSid",
            http_status=422,
        )
    digest = hmac.new(pepper.encode("utf-8"), value.encode("utf-8"), hashlib.sha256).hexdigest()
    return CallSidHash(digest)


def verify_twilio_http_signature(
    auth_token: str,
    public_base_url: str,
    path: str,
    form_params: dict[str, str],
    signature_header: str | None,
) -> bool:
    """Validate X-Twilio-Signature against canonical PUBLIC_BASE_URL + path."""
    if not signature_header:
        return False
    url = f"{public_base_url.rstrip('/')}{path}"
    validator = RequestValidator(auth_token)
    return bool(validator.validate(url, form_params, signature_header))


def verify_twilio_ws_signature(
    auth_token: str,
    public_base_url: str,
    ws_path: str,
    query_params: dict[str, str],
    signature_header: str | None,
) -> bool:
    """Validate X-Twilio-Signature on initial wss:// WebSocket upgrade handshake."""
    if not signature_header:
        return False
    ws_base = public_base_url.rstrip("/").replace("https://", "wss://", 1)
    url = f"{ws_base}{ws_path}"
    if query_params:
        url = f"{url}?{urlencode(sorted(query_params.items()))}"
    validator = RequestValidator(auth_token)
    return bool(validator.validate(url, {}, signature_header))


def mint_ws_jwt(
    secret: str,
    call_sid_hash: CallSidHash,
    ttl_sec: int = 60,
    *,
    now: int | None = None,
) -> tuple[str, Jti, int]:
    """Mint a short-lived HS256 JWT carrying a single-use jti bound to call_sid_hash."""
    issued_at = int(time.time()) if now is None else now
    expires_at = issued_at + ttl_sec
    jti = str(uuid.uuid4())
    payload = {
        "jti": jti,
        "call_sid_hash": str(call_sid_hash),
        "iat": issued_at,
        "exp": expires_at,
        "iss": _JWT_ISSUER,
    }
    token = jwt.encode(payload, secret, algorithm="HS256")
    return token, Jti(jti), expires_at


def verify_ws_jwt(
    secret: str,
    token: str,
    expected_call_sid_hash: CallSidHash,
    *,
    allow_expired: bool = False,
) -> AuthJWTClaims:
    """Verify HS256 JWT signature, issuer, expiry, and constant-time call_sid_hash binding."""
    try:
        decoded = jwt.decode(
            token,
            secret,
            algorithms=["HS256"],
            issuer=_JWT_ISSUER,
            leeway=5,
            options={"verify_exp": not allow_expired},
        )
        claims = AuthJWTClaims.model_validate(decoded)
    except (jwt.PyJWTError, ValueError) as exc:
        raise Trunk09Error(
            ErrorCode.INVALID_JWT,
            "Invalid or expired WebSocket auth token",
            http_status=401,
            ws_close_code=4401,
        ) from exc

    if not hmac.compare_digest(claims.call_sid_hash, str(expected_call_sid_hash)):
        raise Trunk09Error(
            ErrorCode.INVALID_JWT,
            "WebSocket auth token does not match call",
            http_status=401,
            ws_close_code=4401,
        )
    return claims

