"""FastAPI application factory assembling TRUNK 09 ingress, WS relay, SFX, and Noir observability."""

from __future__ import annotations

import hmac
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, Request, WebSocket
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles

from trunk09 import __version__
from trunk09.admission import AdmissionController
from trunk09.config import AppSettings, get_settings, is_public_url
from trunk09.db import (
    InMemoryCallerStore,
    InMemoryMetricsStore,
    InMemoryNonceStore,
    PostgresStore,
)
from trunk09.db.protocol import CallerStore, MetricsStore, NonceStore
from trunk09.errors import ErrorCode, Trunk09Error
from trunk09.fsm import MysteryStateMachine
from trunk09.llm import LLMRouter, build_router_from_settings
from trunk09.security import (
    hash_call_sid,
    hash_caller,
    mint_ws_jwt,
    verify_twilio_http_signature,
    verify_twilio_ws_signature,
)
from trunk09.sfx import get_cue_filename
from trunk09.telemetry import EvalReportReader, TelemetryCollector, log_event
from trunk09.transport import (
    CallSessionRunner,
    build_conversation_relay_twiml,
    build_static_say_twiml,
)
from trunk09.types import APIErrorBody, APIErrorResponse

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
_SFX_DIR = _PROJECT_ROOT / "static" / "sfx"
_STATUS_DIR = _PROJECT_ROOT / "static" / "status"
_EVAL_REPORT_PATH = _PROJECT_ROOT / "eval" / "latest_report.json"

_BUSY_MESSAGES = {
    "MAINTENANCE_ACTIVE": "Exchange undergoing maintenance. Please check Devpost status.",
    "CONCURRENCY_CAP": "All Trunk 09 switchboard circuits are busy. Please call back shortly.",
    "RATE_LIMIT_HOURLY": "You have reached this hour's Trunk 09 call limit. Try again soon.",
    "RATE_LIMIT_DAILY": "You have reached today's Trunk 09 call limit. Call back tomorrow.",
    "SPEND_CAP_REACHED": "Trunk 09 has closed its lines for the night to protect the exchange.",
}


def _extract_bearer(authorization: str | None, x_metrics_token: str | None) -> str:
    if x_metrics_token:
        return x_metrics_token.strip()
    if authorization and authorization.lower().startswith("bearer "):
        return authorization[7:].strip()
    return ""


def _error_response(code: ErrorCode, message: str, status_code: int) -> JSONResponse:
    body = APIErrorResponse(error=APIErrorBody(code=code.value, message=message))
    return JSONResponse(status_code=status_code, content=body.model_dump())


def create_app(
    *,
    settings: AppSettings | None = None,
    caller_store: CallerStore | None = None,
    metrics_store: MetricsStore | None = None,
    nonce_store: NonceStore | None = None,
    llm_router: LLMRouter | None = None,
    eval_report_path: Path | None = None,
) -> FastAPI:
    cfg = settings or get_settings()
    pg_store: PostgresStore | None = None

    if caller_store is None or metrics_store is None or nonce_store is None:
        if cfg.database_url is not None and cfg.database_url.get_secret_value().strip():
            pg_store = PostgresStore(
                cfg.database_url.get_secret_value(),
                pool_min=cfg.db_pool_min,
                pool_max=cfg.db_pool_max,
                retention_days=cfg.retention_days,
            )
            caller_store = caller_store or pg_store
            metrics_store = metrics_store or pg_store
            nonce_store = nonce_store or pg_store
        else:
            caller_store = caller_store or InMemoryCallerStore(retention_days=cfg.retention_days)
            metrics_store = metrics_store or InMemoryMetricsStore()
            nonce_store = nonce_store or InMemoryNonceStore()

    router_instance = llm_router if llm_router is not None else build_router_from_settings(cfg)
    admission = AdmissionController(
        maintenance_mode=cfg.maintenance_mode,
        max_concurrent_calls=cfg.max_concurrent_calls,
        max_calls_per_hour=cfg.max_calls_per_hour_per_caller,
        max_calls_per_day=cfg.max_calls_per_day_per_caller,
        daily_spend_cap_usd=cfg.daily_spend_cap_usd,
        metrics_store=metrics_store,
    )
    telemetry = TelemetryCollector()
    eval_reader = EvalReportReader(eval_report_path or _EVAL_REPORT_PATH)
    fsm = MysteryStateMachine()
    runner = CallSessionRunner(
        settings=cfg,
        caller_store=caller_store,
        metrics_store=metrics_store,
        nonce_store=nonce_store,
        admission=admission,
        telemetry=telemetry,
        fsm=fsm,
        llm_router=router_instance,
    )

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        if pg_store is not None:
            await pg_store.connect(run_migrations=True)
        hydrated = await admission.hydrate()
        log_event("admission_hydrated", daily_spend_usd=f"{hydrated:.5f}")
        yield
        if router_instance is not None:
            await router_instance.aclose()
        if pg_store is not None:
            await pg_store.close()

    app = FastAPI(title="TRUNK 09", version=__version__, lifespan=lifespan)

    if _STATUS_DIR.exists():
        app.mount("/static/status", StaticFiles(directory=str(_STATUS_DIR)), name="status_static")

    async def _require_metrics_token(
        authorization: Annotated[str | None, Header()] = None,
        x_metrics_token: Annotated[str | None, Header(alias="X-Metrics-Token")] = None,
    ) -> None:
        supplied = _extract_bearer(authorization, x_metrics_token)
        expected = cfg.metrics_bearer_token.get_secret_value()
        if not supplied or not hmac.compare_digest(supplied, expected):
            raise HTTPException(
                status_code=401,
                detail=APIErrorResponse(
                    error=APIErrorBody(code=ErrorCode.UNAUTHORIZED.value, message="Invalid metrics token")
                ).model_dump(),
            )

    @app.get("/healthz")
    async def healthz() -> dict[str, object]:
        return {
            "status": "ok",
            "maintenanceMode": cfg.maintenance_mode,
            "version": __version__,
        }

    @app.get("/readyz")
    async def readyz() -> Response:
        try:
            wake_ms = await caller_store.warm_up()
            return JSONResponse(
                status_code=200,
                content={"status": "ready", "dbWakeMs": wake_ms, "flyRegion": cfg.fly_region},
            )
        except Exception:
            return _error_response(ErrorCode.DB_UNAVAILABLE, "Database unavailable", 503)

    @app.post("/twiml")
    async def twiml_webhook(request: Request) -> Response:
        form = await request.form()
        params = {k: str(v) for k, v in form.items()}
        sig = request.headers.get("X-Twilio-Signature")
        if not verify_twilio_http_signature(
            cfg.twilio_auth_token.get_secret_value(),
            cfg.public_base_url,
            "/twiml",
            params,
            sig,
        ):
            log_event("twiml_invalid_sig", level="WARNING", error_code=ErrorCode.INVALID_TWILIO_SIGNATURE.value)
            return _error_response(ErrorCode.INVALID_TWILIO_SIGNATURE, "Invalid Twilio signature", 403)

        if cfg.maintenance_mode:
            xml = build_static_say_twiml(_BUSY_MESSAGES["MAINTENANCE_ACTIVE"])
            return Response(content=xml, media_type="application/xml")

        raw_from = params.get("From", "")
        raw_sid = params.get("CallSid", "")
        try:
            pepper = cfg.caller_hmac_pepper.get_secret_value()
            caller_hash = hash_caller(pepper, raw_from)
            call_sid_hash = hash_call_sid(pepper, raw_sid)
        except Trunk09Error as exc:
            return _error_response(exc.code, exc.message, exc.http_status)

        decision = await admission.check_and_reserve(caller_hash, call_sid_hash)
        if not decision.allowed:
            msg = _BUSY_MESSAGES.get(decision.reason, _BUSY_MESSAGES["CONCURRENCY_CAP"])
            return Response(content=build_static_say_twiml(msg), media_type="application/xml")

        jwt_token, _, _ = mint_ws_jwt(
            cfg.jwt_secret.get_secret_value(),
            call_sid_hash,
            ttl_sec=cfg.jwt_ttl_sec,
        )
        xml = build_conversation_relay_twiml(
            cfg,
            auth_jwt=jwt_token,
            call_sid_hash=str(call_sid_hash),
        )
        return Response(content=xml, media_type="application/xml")

    @app.post("/call-ended")
    async def call_ended_webhook(request: Request) -> Response:
        form = await request.form()
        params = {k: str(v) for k, v in form.items()}
        sig = request.headers.get("X-Twilio-Signature")
        if not verify_twilio_http_signature(
            cfg.twilio_auth_token.get_secret_value(),
            cfg.public_base_url,
            "/call-ended",
            params,
            sig,
        ):
            return _error_response(ErrorCode.INVALID_TWILIO_SIGNATURE, "Invalid Twilio signature", 403)
        raw_sid = params.get("CallSid", "")
        if raw_sid:
            try:
                call_sid_hash = hash_call_sid(cfg.caller_hmac_pepper.get_secret_value(), raw_sid)
                await admission.release(call_sid_hash)
            except Trunk09Error as exc:
                return _error_response(exc.code, exc.message, exc.http_status)
        return Response(
            content='<?xml version="1.0" encoding="UTF-8"?><Response><Hangup/></Response>',
            media_type="application/xml",
        )

    @app.get("/sfx/{cue_filename}")
    async def serve_sfx(cue_filename: str) -> Response:
        if not cue_filename.endswith(".mp3") or "/" in cue_filename or "\\" in cue_filename:
            return _error_response(ErrorCode.VALIDATION_ERROR, "Invalid SFX cue", 404)
        cue_stem = cue_filename[:-4]
        try:
            allowed_name = get_cue_filename(cue_stem)
        except ValueError:
            return _error_response(ErrorCode.VALIDATION_ERROR, "Unknown SFX cue", 404)
        asset = _SFX_DIR / allowed_name
        if not asset.exists():
            return _error_response(ErrorCode.VALIDATION_ERROR, "SFX asset missing", 404)
        return FileResponse(str(asset), media_type="audio/mpeg")

    @app.websocket("/ws/relay")
    async def ws_relay(websocket: WebSocket) -> None:
        if cfg.maintenance_mode:
            await websocket.close(code=1013)
            return
        sig = websocket.headers.get("x-twilio-signature")
        must_verify_sig = (
            cfg.env in {"staging", "prod"}
            or is_public_url(cfg.public_base_url)
            or sig is not None
        )
        if must_verify_sig:
            query_params = dict(websocket.query_params)
            if not verify_twilio_ws_signature(
                cfg.twilio_auth_token.get_secret_value(),
                cfg.public_base_url,
                "/ws/relay",
                query_params,
                sig,
            ):
                log_event("ws_invalid_sig", level="WARNING", error_code=ErrorCode.INVALID_TWILIO_SIGNATURE.value)
                await websocket.close(code=4403)
                return
        await websocket.accept()
        await runner.run(websocket)

    @app.get("/metrics", dependencies=[Depends(_require_metrics_token)])
    @app.get("/api/status", dependencies=[Depends(_require_metrics_token)])
    async def metrics_snapshot() -> dict[str, object]:
        adm = await admission.snapshot()
        tel = await telemetry.snapshot()
        db_snap = await metrics_store.summary_snapshot()
        return {
            **adm,
            **db_snap,
            **tel,
            "llmFailoverTotal": router_instance.failover_total if router_instance is not None else 0,
            "latestEval": eval_reader.read(),
            "configuredProvider": cfg.llm_primary_provider.value,
            "configuredModel": cfg.llm_primary_model,
            "transportMode": cfg.transport_mode,
            "flyRegion": cfg.fly_region,
        }

    @app.get("/status")
    async def status_page() -> Response:
        index = _STATUS_DIR / "index.html"
        if not index.exists():
            return _error_response(ErrorCode.INTERNAL_ERROR, "Status page missing", 404)
        return FileResponse(str(index), media_type="text/html")

    return app


app = create_app()

