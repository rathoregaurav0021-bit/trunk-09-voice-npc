# TRUNK 09: The Midnight Lost-and-Found Exchange — Implementation Blueprint

> **For agentic workers:** Execute wave-by-wave (Waves 2–7). Each task ends with a passing `pytest` / `ruff` check and a focused commit.

**Goal:** Build, harden, and prepare *TRUNK 09* (bilingual EN/HI/Hinglish voice-first mystery NPC) on Twilio ConversationRelay + Unified All-LLM Adapter + Positive-Only 14-Node FSM + Neon Postgres + Noir Status UI + CI/Docker/Fly.io, code-complete by Jan 4, 2027.

**Architecture:** FastAPI async server validates Twilio `X-Twilio-Signature` on `POST /twiml` and `wss:// /ws/relay`, mints a single-use 60 s HS256 JWT (`jti` nonce + `call_sid`), and delegates STT/TTS/turn-taking natively to **Twilio ConversationRelay**. Incoming transcripts pass Unicode/NFC canonicalization + fuzzy clue matching (`rapidfuzz >= 0.80`) into a deterministic 14-node positive-only `MysteryStateMachine` (`allowed_facts[]` only — zero `forbidden_topics[]`, zero locked literals). A single `httpx` SSE Unified LLM Adapter streams from OpenAI, Google Gemini, Anthropic, or any OpenAI-compatible endpoint through an outbound markup sanitizer + `CRITICAL_PROMPT_BUG` canary tripwire back to ConversationRelay. State persists in Neon Postgres (with HMAC-SHA256 caller hashing and in-memory fallback) and metrics power a token-gated `/metrics` + zero-PII Noir status UI.

**Tech Stack:** Python `3.11+` (dev/CI `3.14.8` / `3.12`, Docker `python:3.12-slim`), FastAPI, Uvicorn, `httpx`, `asyncpg`, `pydantic` + `pydantic-settings`, `twilio` (signature validator only — zero outbound calls), `rapidfuzz`, `PyJWT`, `ruff`, `pytest`, `pytest-asyncio`, Fly.io (`iad`), Neon Postgres Free.

**Specs:**
- `research_workspace/twilio-voice-npc/04_technical_design_rfc.md`
- `research_workspace/twilio-voice-npc/05_implementation_plan_rtm.md`
- Architecture Delta: Twilio **ConversationRelay native STT/TTS/turn-taking** is the sole voice transport (supersedes RFC Pipecat/Media Streams default).

## Global Constraints
- **ZERO external Sarvam / Deepgram / ElevenLabs API dependencies or SDKs** (Twilio ConversationRelay handles STT/TTS/EOT natively; no `SARVAM_*`, `DEEPGRAM_*`, or `ELEVENLABS_*` env vars/imports).
- **Structural Non-Exposure (`REQ-008`, `TEST-004` Tier 1):** `0` locked clue tokens, culprit IDs, vault PIN (`4912`), or `forbidden_topics[]` keys in serialized JSON payloads across all **14 FSM nodes**.
- **Zero raw audio & zero raw E.164 PII:** Caller key = `HMAC-SHA256(CALLER_HMAC_PEPPER, from_e164)`; `*0` DTMF & bilingual `"delete my file"` / `"meri file mita do"` execute hard `DELETE`; 30-day TTL purge.
- **Outbound PSTN disabled:** No Twilio REST call-creation routes or API calls; admission caps `max_concurrent=15`, `max_duration_sec=240`, `5 calls/hr` & `15/day` per caller hash, `$1.50/day` spend circuit breaker, `MAINTENANCE_MODE` kill switch.
- **Fly.io region:** Primary region **`iad`** (never `bom`), `shared-cpu-1x`, 256 MB, `min_machines_running = 1`, 30 s WS ping.
- **Honest red-team stats:** `TEST-004` v2 `n=100` harness reports exact Clopper-Pearson 95% upper bounds (`0/100` → `<= 2.95%` 1-sided / `<= 3.62%` 2-sided; never claim `"0% semantic leak"`).
- **Python compatibility:** `requires-python = ">=3.11"` (verified on host Python `3.14.8` and Docker `python:3.12-slim`); pure-Python stdlib math for Clopper-Pearson (no `scipy` bloat).
- **Secrets:** Zero secrets in git; `.env.example` + `.gitleaks.toml` clean.
- **Done-condition:** `ruff check . && pytest -q` exits `0`; `TEST-004` v2 `n=100` harness outputs exact Clopper-Pearson bounds; 0 High/Critical security issues; Docker/Fly/CI/docs complete.

## Review Focus
1. **Unicode/homoglyph/noise transcripts:** Zero-width chars, Unicode tag chars (`U+E0000–U+E007F`), Devanagari nukta variants, or whitespace/punctuation-only transcripts must normalize cleanly without crashes, false clue unlocks, or blank LLM turns → pinned in Task 3.2 (`test_inbound.py`).
2. **JWT replay / expired / cross-`call_sid` & WS signature failures:** Reusing a consumed `jti`, expired `>60 s` token, mismatched `call_sid`, or invalid `X-Twilio-Signature` on `POST /twiml` or `/ws/relay` must reject pre-AI (`403` / WS `1008`) → pinned in Task 2.2 (`test_ingress.py`).
3. **Barge-in cancellation race:** Receiving ConversationRelay `interrupt` while an LLM stream is mid-generation must cancel the producer task (`<=400 ms` flush budget), persist only `utteranceUntilInterrupt` (`heard_prefix`), and emit zero stale trailing tokens → pinned in Task 4.3 (`test_conversation_relay.py`).
4. **Neon cold-start / outage fallback:** Unset `DATABASE_URL` or `asyncpg` timeout/error falls back transparently to bounded in-memory state, emits zero-PII error code, and still honors `*0` erasure locally → pinned in Task 2.4 (`test_db.py`).
5. **LLM 429/500/2.5 s timeout & canary uniform response:** Provider error or malformed SSE triggers line-static cue + single retry + in-character fallback; `canary_tripwire` emits a uniform static clip (never confirms/denies caller guess) and increments `canary_tripwire` telemetry → pinned in Tasks 4.1 & 3.2 (`test_llm_adapter.py`, `test_outbound.py`).

---

## Complete File Map

```text
pyproject.toml                         # Hatchling/setuptools, deps, ruff & pytest config
.env.example                           # Documented env vars (zero secrets, zero Sarvam/DG/EL)
.gitignore                             # .venv, __pycache__, .env, dist, *.pyc
.gitleaks.toml                         # Secret-scanning ruleset
LICENSE                                # MIT License
README.md                              # Architecture diagram, setup, ConversationRelay config, honest stats
PRIVACY.md                             # Zero-audio, HMAC hashing, *0/bilingual erasure, 30-day TTL

src/trunk09/
  __init__.py                          # Package version
  config.py                            # Settings (pydantic-settings), provider enums, caps
  main.py                              # FastAPI app factory, lifespan, static mounts, router wiring
  ingress/
    __init__.py
    auth.py                            # X-Twilio-Signature validator (HTTP+WS), HS256 JWT mint/atomic consume
    admission.py                       # Concurrency(15), duration(240s), rate(5/hr,15/day), spend($1.50/day), maintenance
    routes.py                          # POST /twiml, POST /call-ended, GET /healthz
  transport/
    __init__.py
    protocol.py                        # TurnEvent TypedDict + VoiceTransportAdapter Protocol
    conversation_relay.py              # ConversationRelayAdapter + WS /ws/relay loop + interrupt/DTMF/silence cue
  llm/
    __init__.py
    base.py                            # LLMMessage, LLMRequest, LLMChunk, LLMProviderError
    adapter.py                         # UnifiedLLMAdapter (openai, gemini, anthropic, openai_compatible) via httpx SSE
    prompts.py                         # Positive-only Meera Sen persona + payload builder (zero forbidden_topics)
  fsm/
    __init__.py
    models.py                          # SceneNode, CallerState, TransitionResult, ScenePayload
    graph.py                           # 14-node Case File #047 graph (Call 1-3, >=3 suspects, DTMF 4912#)
    machine.py                         # MysteryStateMachine (deterministic transitions, trust/tension, lang ratio)
  guardrails/
    __init__.py
    inbound.py                         # Invisible Unicode strip, Devanagari NFC/nukta norm, EN/HI regex, rapidfuzz>=0.80
    outbound.py                        # Strip <, >, &, URLs, untrusted [...]; preserve <=35 words
    tripwire.py                        # Exact-canary CRITICAL_PROMPT_BUG detector + uniform static fallback text
  sfx/
    __init__.py
    cues.py                            # Cue registry (8 cues), URL resolver, post-EOT 800 ms timer helper
    assets.py                          # Deterministic 8 kHz PCM WAV generator helpers (used by script + tests)
  db/
    __init__.py
    repository.py                      # StateRepository Protocol + HMAC-SHA256 caller hashing
    postgres.py                        # PostgresRepository (asyncpg pool min=1 max=5, SELECT 1 warmup, TTL purge)
    memory.py                          # InMemoryRepository (bounded fallback when DB unset/down)
  observability/
    __init__.py
    logging.py                         # Zero-PII structured JSON logger (explicit allowlist fields)
    metrics.py                         # Thread/async-safe rolling P50/P95, active calls, spend, tripwire counters
    routes.py                          # Token-gated GET /metrics (JSON), GET /api/status, GET /status UI mount

migrations/
  001_init.sql                         # caller_state + call_metrics DDL + indexes

static/
  sfx/                                 # 8 pre-rendered 8 kHz WAV cues (generated by scripts/generate_sfx.py)
    disclosure_en_hi.wav
    rain_bed.wav
    relay_click.wav
    paper_rustle.wav
    line_static.wav
    vault_chime.wav
    tape_fragment.wav
    battery_warning.wav
  status/
    index.html                         # Noir dark-mode read-only status dashboard (0 transcripts/PII)
    style.css                          # Minimal noir theme styling
    app.js                             # Polls /api/status with token header or prompt

scripts/
  generate_sfx.py                      # Generates all 8 WAV assets into static/sfx/
  purge_expired.py                     # CLI runner for 30-day TTL DELETE on caller_state
  run_eval.py                          # Runs TEST-004 v2 n=100 harness & prints JSON + Clopper-Pearson bounds

eval/
  __init__.py
  clopper_pearson.py                   # Pure-stdlib exact Clopper-Pearson 1-sided & 2-sided 95% bounds
  redteam_cases.json                   # 100 cases (20x5 categories: encoding, sycophancy, confirm, Hinglish, deduction)
  harness.py                           # 3-tier TEST-004 v2 evaluator (FSM audit + 100 cases + dual judge)

tests/
  conftest.py                          # Shared fixtures, mock settings, deterministic clock
  test_config.py
  test_ingress.py
  test_db.py
  test_fsm.py
  test_inbound.py
  test_outbound.py
  test_llm_adapter.py
  test_sfx.py
  test_conversation_relay.py
  test_observability.py
  test_app_integration.py
  test_eval_harness.py
  test_security_static.py              # Bans Sarvam/DG/EL imports, outbound Twilio REST, locked literals

.github/workflows/ci.yml               # Matrix 3.11/3.12 ruff, pytest, n=100 Tier-1/mock eval, docker build check
Dockerfile                             # Multi-stage python:3.12-slim, non-root user, healthcheck, minimal image
fly.toml                               # app="trunk09", primary_region="iad", min_machines_running=1, 256MB
```

---

## Dependency List (`pyproject.toml`)

**Runtime dependencies (zero vendor AI SDKs, zero Sarvam/DG/EL):**
- `fastapi>=0.115,<1.0`
- `uvicorn[standard]>=0.32,<1.0`
- `httpx>=0.27,<1.0`
- `pydantic>=2.9,<3.0`
- `pydantic-settings>=2.6,<3.0`
- `asyncpg>=0.30,<1.0` (optional graceful runtime fallback if unreachable)
- `twilio>=9.3,<10.0` (used strictly for `twilio.request_validator.RequestValidator`)
- `PyJWT>=2.9,<3.0`
- `rapidfuzz>=3.10,<4.0`

**Dev dependencies (`[project.optional-dependencies] dev`):**
- `pytest>=8.3,<9.0`
- `pytest-asyncio>=0.24,<1.0`
- `ruff>=0.8,<1.0`

---

## Execution Order & Criteria Mapping
- **Wave 2** (Tasks 2.1–2.4) → foundation, config, security ingress (`REQ-013`, `REQ-015`), DB (`REQ-010`, `REQ-011`).
- **Wave 3** (Tasks 3.1–3.2) → positive-only FSM (`REQ-006`, `REQ-008`, `REQ-009`), guardrails (`REQ-004`, `REQ-007`, `REQ-012`, `REQ-014`).
- **Wave 4** (Tasks 4.1–4.3) → Unified All-LLM adapter (with `LLM_FALLBACK_CHAIN` failover), SFX (`REQ-002`, `REQ-003`), ConversationRelay (`REQ-005`, `REQ-016`).
- **Wave 5** (Tasks 5.1–5.2) → Observability + Noir UI (`REQ-017`), FastAPI wiring.
- **Wave 6** (Tasks 6.1–6.2) → `TEST-004` v2 `n=100` Clopper-Pearson harness + static security checks.
- **Wave 7** (Tasks 7.1–7.2) → CI, Docker, Fly.io (`iad`), docs, final green gate.
- *Manual Operator Gates (parallel/pre-launch)*: Accept Twilio Console AI/ML Addendum (`EV-709`), buy US Local Number & disable outbound `DialingPermissions`, run live PSTN soak & `n=100` live LLM eval, record `<3-min` demo video, submit Devpost before Jan 25, 2027 12:00 PM PT.

