# TRUNK 09 — Interface, Wire & Schema Contracts (`docs/contracts.md`)

- **Status**: Locked v1.0 (MVP — ConversationRelay-first + Unified All-LLM Adapter)
- **Branch**: `orchestrator/trunk-09-mvp`
- **Runtime**: Python `3.11+`, FastAPI + Uvicorn (async), `asyncpg`, `pydantic>=2.9`, `pydantic-settings>=2.6`, `httpx`, `PyJWT` (HMAC-SHA256), `twilio` (RequestValidator/TwiML only), `rapidfuzz`
- **Grounding**: `04_technical_design_rfc.md` (DES-001..DES-007) + `knowledge_base/track_B.md` (§4–5)
- **Design Rule**: Validate strictly at system boundaries (Twilio HTTP/WS, LLM API responses, env vars). Internal modules exchange validated Pydantic models / typed dataclasses and share one `Trunk09Error` hierarchy.

---

## 1. Architectural Scope & Dependency Boundary

### 1.1 MVP Scope Decision
- **Twilio ConversationRelay (`wss://.../ws/relay`)** owns STT (Deepgram `nova-3-general`), TTS (ElevenLabs v4 / v4 Turbo), VAD/EOT turn detection, and barge-in interruption natively.
- The `VoiceTransportAdapter` `Protocol` remains abstracted for future transport swaps without modifying FSM, guardrails, DB, or LLM routing.
- **Forbidden Dependencies (CI-enforced import & config check)**:
  - `sarvamai` / any Sarvam SDK or API key
  - `deepgram-sdk` / any Deepgram API client or key
  - `elevenlabs` / any ElevenLabs API client or key
  - `pipecat-ai` / raw audio DSP libraries (`pyaudio`, `numpy`, `scipy`, `audioop`)

### 1.2 Package Layout & Acyclic Import Direction

```text
src/trunk09/
├── config.py          # AppSettings (Pydantic BaseSettings) — leaf
├── errors.py          # Trunk09Error hierarchy & ErrorCode enum — leaf
├── types.py           # Branded NewTypes, StrEnums, shared Pydantic v2 schemas — leaf
├── security.py        # HMAC hashing, X-Twilio-Signature verifier, JWT/jti mint & verify
├── admission.py       # Concurrency (15), rate limits (5/hr, 15/day), spend cap ($1.50/day), MAINTENANCE_MODE
├── sfx/
│   ├── __init__.py
│   ├── cues.py        # Allowlisted SfxCueId -> filename/URL resolver, 800 ms cue constant
│   └── assets.py      # Deterministic 8 kHz mono WAV/MP3 stinger synthesis helpers
├── db/
│   ├── __init__.py
│   ├── protocol.py    # CallerStore, MetricsStore, NonceStore Protocols
│   ├── postgres.py    # asyncpg pool + DDL runner + Neon warm-up + TTL purge + fallback
│   └── memory.py      # Ephemeral bounded in-memory store (fallback / tests)
├── fsm/
│   ├── __init__.py
│   ├── nodes.py       # 15 NodeIds, positive-only scene definitions (zero forbidden_topics)
│   ├── prompts.py     # Positive-Only Prompt JSON serializer (extra="forbid")
│   └── engine.py      # MysteryStateMachine (DTMF 4912# / *0, fuzzy triggers, trust/tension)
├── guardrails/
│   ├── __init__.py
│   ├── inbound.py     # Invisible-Unicode strip, Devanagari NFC/nukta, regex filter, rapidfuzz >= 80
│   └── outbound.py    # Markup/URL/SSML stripper, EL v4 tag allowlist, CRITICAL_PROMPT_BUG canary tripwire
├── llm/
│   ├── __init__.py
│   ├── protocol.py    # LLMProvider Protocol, LLMRouter, request/stream/usage/pricing models
│   ├── router.py      # Primary -> fallback chain, 2.5s TTFT timeout, 1 retry, cost accounting
│   ├── openai.py      # OpenAI Chat Completions SSE adapter (httpx)
│   ├── gemini.py      # Google Gemini streamGenerateContent SSE adapter (httpx)
│   ├── anthropic.py   # Anthropic Messages SSE adapter (httpx)
│   └── openai_compat.py # Generic OpenAI-Compatible adapter (Groq, OpenRouter, Together, Ollama, etc.)
├── transport/
│   ├── __init__.py
│   ├── protocol.py    # VoiceTransportAdapter Protocol + TurnEvent TypedDict
│   ├── twiml.py       # TwiML builders (ConversationRelay + MAINTENANCE_MODE + busy/hangup)
│   ├── relay_models.py # Pydantic v2 ConversationRelay inbound/outbound wire schemas
│   └── relay_ws.py    # FastAPI WebSocket adapter + session loop + initial silence & 240s timers
├── telemetry.py       # Zero-PII structured JSON logger (strict allowlist) + /metrics snapshot
└── main.py            # FastAPI app factory, routes, static mounts (/sfx, /status), lifespan
```

**Import DAG Rule**:
- `llm/*` MUST NOT import `db/*`, `fsm/*`, or `transport/*`.
- `fsm/*` MUST NOT import `llm/*`, `transport/*`, or `db/postgres.py`.
- All callers use `CallerHash` / `CallSidHash` (64 lowercase hex HMAC-SHA256).

---

## 2. Configuration Contract (`trunk09/config.py`)

Key `AppSettings` fields (`pydantic-settings`, frozen, `env_file=".env"`, `extra="ignore"`):
- `env`: `"dev" | "staging" | "prod"` (default `"dev"`)
- `public_base_url`: exact canonical `https://host` (no trailing slash; NEVER read `Host` header)
- `maintenance_mode`: `bool = False`
- `transport_mode`: `"conversation_relay" = "conversation_relay"`
- `metrics_bearer_token`: `SecretStr`
- `fly_region`: `str = "iad"` (validator rejects `"bom"`!)
- Twilio XML config (NO external API keys!): `twilio_auth_token`, `twilio_voice_en_in`, `twilio_voice_hi_in`, `twilio_voice_multi`, `twilio_voice_en_us`, `elevenlabs_text_normalization`, `relay_turn_min_silence_ms` (`300`, 100–2000), `relay_eot_threshold` (`0.8`, 0.5–0.9), `relay_speech_timeout_ms` (`2000`, `>= turn_min_silence_ms + 300`), `initial_silence_timeout_sec` (`12`)
- Security: `jwt_secret` (`>= 32` chars), `jwt_ttl_sec` (`60`), `caller_hmac_pepper` (`>= 32` chars), `canary_tokens` (list of exact serialization-bug strings; NEVER put into prompts!)
- Admission & Caps: `max_concurrent_calls=15`, `max_call_duration_sec=240`, `max_calls_per_hour_per_caller=5`, `max_calls_per_day_per_caller=15`, `daily_spend_cap_usd=Decimal("1.50")`
- Database: `database_url: SecretStr | None = None` (graceful `InMemory` fallback when unset/unreachable), `db_pool_min=1`, `db_pool_max=5`, `retention_days=30`
- Unified All-LLM Router: `llm_primary_provider` (`"openai" | "google_gemini" | "anthropic" | "openai_compatible"`), `llm_primary_model`, `llm_fallback_chain` (optional comma-separated `provider:model` pairs for ordered multi-LLM failover), `llm_ttft_timeout_ms=2500`, `llm_max_retries=1`, `llm_max_output_tokens=96`, `llm_temperature=0.65`, plus optional `openai_api_key`, `openai_base_url`, `gemini_api_key`, `anthropic_api_key`, `openai_compat_api_key`, `openai_compat_base_url`.

---

## 3. Shared Types & Error Contract

- **Branded IDs**: `CallerHash`, `CallSidHash` (64-char lowercase hex HMAC-SHA256), `SessionId`, `Jti` (UUIDv4).
- **15 `NodeId` values** (*Case File #047*):
  - Call 1 (5): `C1_HOOK`, `C1_MISTAKEN_ID`, `C1_TIFFIN_CLUE`, `C1_TAPE_FRAGMENT`, `C1_CLIFFHANGER`
  - Call 2 (5): `C2_RETURN_GREETING`, `C2_TRUST_CHECK`, `C2_TAPE_CLUE`, `C2_SUSPECT_CONFRONT`, `C2_LOCKER_HINT`
  - Call 3 (5): `C3_VAULT_ENTRY`, `C3_FINAL_CHOICE`, `C3_ENDING_TRUTH`, `C3_ENDING_COVERUP`, `C3_ENDING_BETRAYAL`
- **`ClueId`**: `CLUE_TIFFIN`, `CLUE_TAPE_NUM`, `CLUE_TIMETABLE`, `CLUE_CONDUCTOR`.
- **`SfxCueId`** (8 stingers): `disclosure_en_hi`, `rain_intro`, `relay_click`, `paper_rustle`, `line_static`, `vault_chime`, `tape_stinger`, `battery_warning`.
- **`ProviderKind`**: `openai`, `google_gemini`, `anthropic`, `openai_compatible`.
- **`EndedReason`**: `normal`, `cap_240s`, `reset`, `error`, `circuit_break`, `maintenance`, `silence_timeout`.
- **`ErrorCode` / `Trunk09Error`**: `INVALID_TWILIO_SIGNATURE` (403/4403), `INVALID_JWT`/`JWT_REPLAY` (401/4401), `UNAUTHORIZED` (401), `VALIDATION_ERROR` (422), `INVALID_WIRE_MESSAGE` (1007), `MAINTENANCE_ACTIVE` (200 TwiML/1013), `CONCURRENCY_CAP`/`RATE_LIMIT_*`/`SPEND_CAP_REACHED` (200 TwiML/4429), `LLM_TIMEOUT`/`LLM_PROVIDER_ERROR`/`LLM_INVALID_RESPONSE`, `DB_UNAVAILABLE`, `CRITICAL_PROMPT_BUG`, `INTERNAL_ERROR`.

---

## 4. Security, Admission & Wire Endpoints

- **`POST /twiml`**: validates `X-Twilio-Signature` via `PUBLIC_BASE_URL + "/twiml"` → checks `MAINTENANCE_MODE` → `AdmissionController.check_and_reserve()` → mints 60s HS256 JWT (`jti` bound to `call_sid_hash`) → returns `<Connect action=".../call-ended"><ConversationRelay ...>` XML (with `<Language code="en-IN">`, `<Language code="hi-IN">`, `<Parameter name="auth_jwt">`, `<Parameter name="call_sid_hash">`).
- **`POST /call-ended`**: validates `X-Twilio-Signature` → releases slot → returns `<Response><Hangup/></Response>`.
- **`WS /ws/relay`**: validates `X-Twilio-Signature` on initial handshake (when `env != "dev"` or header present; enforces strict `4403` reject when missing in `staging`/`prod`) → verifies JWT + atomic `NonceStore.claim_initial()` on `setup.connectionType == "initial"` (or `verify_reconnect()` on `"reconnect"`, `1..5`).
- **`GET /sfx/{cue_id}.mp3`**: serves allowlisted pre-rendered stingers only (`404` on unknown/path traversal).
- **`GET /healthz`**: liveness JSON. **`GET /readyz`**: DB `SELECT 1` readiness (`200` / `503`).
- **`GET /metrics`** & **`GET /api/status`**: Bearer-token gated (`Authorization: Bearer <token>` or `X-Metrics-Token`), zero PII.
- **`GET /status`**: dark-mode Noir status dashboard (read-only, zero transcripts/E.164).

### ElevenLabs v4 Voice Catalog & Tag Policy (via Twilio ConversationRelay)
- `multi`: `ygiXC2Oa1BiHksD3WkJZ-v4-0.35_0.8`
- `hi-IN`: `IvLWq57RKibBrqZGpQrC-v4-0.35_0.8`
- `en-IN`: `mCQMfsqGDT6IDkEKR20a-v4-0.35_0.8`
- `en-US`: `UgBBYS2sOqTuMpoF3BR0`
- **Zero SSML** (`<break>`, `<prosody>`, `<emphasis>`, `<speak>`, `<`, `>`, `&` stripped).
- **`EL_V4_TAG_ALLOWLIST`**: `[whispering]`, `[sarcastic]`, `[sighs]`, `[laughs]`, `[clears throat]`, `[gasp]`, `[slow, low voice]`, `[unhurriedly]`. (`[neutral]` banned!)
- **`RelayPlayCmd.loop`**: strictly `>= 1` (`loop=0` repeats 1,000× in Twilio!).

---

## 5. Unified All-LLM Router (`trunk09/llm/`)
- Single `LLMProvider` streaming protocol (`stream_chat(request) -> AsyncIterator[LLMStreamChunk]`).
- Implementations: `OpenAIProvider`, `GeminiProvider`, `AnthropicProvider`, `OpenAICompatProvider` (via `httpx` async SSE — zero heavy vendor SDK lock-in!).
- `LLMRouter.stream_with_fallback(request)`: tries primary (`ttft_timeout_ms=2500`, `max_retries=1` before first delta), then walks `fallback_chain` sequentially; NEVER splices tokens mid-stream after first chunk yielded; records estimated cost via `ModelPricing`.

---

## 6. Guardrails, Positive-Only Prompt & Postgres DDL

- **Inbound (`< 20 ms`)**: strip invisible Unicode (`U+200B–U+200F`, `U+202A–U+202E`, `U+2060–U+206F`, `U+FEFF`, `U+E0000–U+E007F`), Devanagari `NFC` + nukta folding, EN/HI injection regex flag, bilingual erasure detector (`"delete my file"`, `"erase my file"`, `"meri file mita do"`, `"mera record mita do"`), `rapidfuzz.fuzz.token_set_ratio >= 80` clue matching.
- **Outbound (`< 2 ms`)**: exact-canary `CRITICAL_PROMPT_BUG` tripwire → returns `UNIFORM_BUG_FALLBACK` (identical string for every hit — zero differential oracle!); strips SSML/XML/HTML/URLs/`[neutral]`/non-allowlisted `[...]`; enforces `<= 35` words per turn.
- **Positive-Only `PromptPayload`**: `extra="forbid"` on `PromptPayload`, `SceneContext`, and `MemoryContext`; contains `allowed_facts[]` ONLY (plus balanced `suspect_dossier_focus[]` when a single suspect is interrogated post-tiffin); ZERO `forbidden_topics[]`, ZERO locked clues/PIN (`4912`) across all 15 `NodeId` payloads.
- **Postgres DDL (`migrations/001_init.sql`, `migrations/002_authored_endings.sql`)**: `caller_state`, `call_metrics`, and `jwt_nonces` with exact `CHECK` constraints, `expires_at` 30-day TTL index, and `PRIMARY KEY (jti)`. `002_authored_endings.sql` upgrades legacy `C3_ENDING_OTHER` rows idempotently to `C3_ENDING_COVERUP` / `C3_ENDING_BETRAYAL`.

---

## 7. Wave 2 & Wave 3 Contract Checklist
- [x] Zero imports/dependencies for Sarvam, Deepgram, ElevenLabs, or Pipecat SDKs.
- [x] `X-Twilio-Signature` verified via `PUBLIC_BASE_URL` on `/twiml`, `/call-ended`, AND `/ws/relay` handshake (never `Host` header).
- [x] 60s HS256 JWT (`jti` nonce) bound to `call_sid_hash`; atomic single-use `PRIMARY KEY (jti)` claim on `initial`, bound reconnect check (`1..5`) on `reconnect`.
- [x] `MAINTENANCE_MODE=true` serves static TwiML with zero DB/LLM spend and closes WS with `1013`.
- [x] Admission caps enforced: `15` concurrent, `240s` max duration, `5/hr`, `15/day`, `$1.50/day` hard spend breaker.
- [x] `PromptPayload` contains `allowed_facts[]` ONLY (`extra="forbid"`, zero `forbidden_topics[]`, zero locked clues/PIN across all 15 nodes).
- [x] Outbound sanitizer strips all SSML/XML/HTML/URLs/`[neutral]` and allows ONLY the 8 `EL_V4_TAG_ALLOWLIST` tags.
- [x] `CRITICAL_PROMPT_BUG` canary tripwire emits `UNIFORM_BUG_FALLBACK` (identical string/behavior — zero differential oracle).
- [x] All caller keys use `HMAC-SHA256(CALLER_HMAC_PEPPER, canonical_e164)`. Zero raw E.164/CallSid/audio/transcripts logged or stored.
- [x] Unified All-LLM Router supports OpenAI, Google Gemini, Anthropic Claude, and any OpenAI-Compatible API with timeout/retry/fallback chain and per-model cost accounting.

