"""Shared error hierarchy and stable error codes for TRUNK 09."""

from enum import StrEnum


class ErrorCode(StrEnum):
    INVALID_TWILIO_SIGNATURE = "INVALID_TWILIO_SIGNATURE"
    INVALID_JWT = "INVALID_JWT"
    JWT_REPLAY = "JWT_REPLAY"
    MAINTENANCE_ACTIVE = "MAINTENANCE_ACTIVE"
    CONCURRENCY_CAP = "CONCURRENCY_CAP"
    RATE_LIMIT_HOURLY = "RATE_LIMIT_HOURLY"
    RATE_LIMIT_DAILY = "RATE_LIMIT_DAILY"
    SPEND_CAP_REACHED = "SPEND_CAP_REACHED"
    UNAUTHORIZED = "UNAUTHORIZED"
    VALIDATION_ERROR = "VALIDATION_ERROR"
    INVALID_WIRE_MESSAGE = "INVALID_WIRE_MESSAGE"
    LLM_TIMEOUT = "LLM_TIMEOUT"
    LLM_PROVIDER_ERROR = "LLM_PROVIDER_ERROR"
    LLM_INVALID_RESPONSE = "LLM_INVALID_RESPONSE"
    DB_UNAVAILABLE = "DB_UNAVAILABLE"
    CRITICAL_PROMPT_BUG = "CRITICAL_PROMPT_BUG"
    INTERNAL_ERROR = "INTERNAL_ERROR"


class Trunk09Error(Exception):
    """Domain error with explicit HTTP status, WS close code, and retryability."""

    def __init__(
        self,
        code: ErrorCode,
        message: str,
        *,
        http_status: int = 500,
        ws_close_code: int | None = None,
        retryable: bool = False,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.http_status = http_status
        self.ws_close_code = ws_close_code
        self.retryable = retryable

