# *TRUNK 09 — The Midnight Lost-and-Found Exchange*

> **Twilio Voice AI Hackathon — Track 2: The Voice-First NPC**
> Dial a rain-soaked 1994 railway switchboard. Interrogate **Operator Meera Sen** in English, Hindi, or Hinglish. Unlock *Vault 09* across a 3-call episodic mystery arc.

---

## Architecture

*TRUNK 09* delegates STT (Deepgram `nova-3-general`), TTS (ElevenLabs `-v4` expressive acting tags), ML turn detection, and barge-in natively to **Twilio ConversationRelay** — zero external Sarvam, Deepgram, or ElevenLabs API keys required.

```mermaid
flowchart LR
  Caller["PSTN Caller (EN/HI/Hinglish + DTMF)"] --> Twilio["Twilio US Local (+1) + ConversationRelay"]
  Twilio -->|"POST /twiml (X-Twilio-Signature)"| Ingress["FastAPI Ingress + Admission Caps"]
  Ingress -->|"Connect+ConversationRelay (+60s JWT)"| Twilio
  Twilio -->|"wss:// /ws/relay (Sig + Atomic jti)"| WS["ConversationRelayAdapter"]
  WS --> GuardIn["Unicode Strip + NFC + Fuzzy Match"]
  GuardIn --> FSM["Positive-Only 14-Node FSM"]
  FSM <--> DB["Neon Postgres (HMAC Hash State)"]
  FSM -->|"allowed_facts[] ONLY"| Router["Unified All-LLM Router"]
  Router --> OpenAI["OpenAI"]
  Router --> Gemini["Google Gemini"]
  Router --> Anthropic["Anthropic Claude"]
  Router --> Compat["OpenAI-Compatible (Groq/OpenRouter/Ollama)"]
  Router --> GuardOut["SSML/URL Strip + EL-v4 Allowlist + Bug Tripwire"]
  GuardOut --> Twilio
  WS -.->|"Zero-PII JSON"| Obs["/metrics & Noir /status UI"]
```

---

## Features
- **Zero-Menu Diegetic Onboarding**: Brief upfront AI/privacy disclosure, sequential Noir MP3 stingers (`relay_click`, `rain_intro`, `paper_rustle`, `tape_stinger`, `vault_chime`, `line_static`), and ElevenLabs `-v4` acting tags (`[whispering]`, `[sighs]`, `[gasp]`).
- **Unified All-LLM Support**: Bring **any** LLM via `LLM_PRIMARY_PROVIDER` (`openai`, `google_gemini`, `anthropic`, `openai_compatible`) with optional ordered failover (`LLM_FALLBACK_CHAIN`).
- **Dual Spoiler-Containment Design** *(honest statistical reporting)*:
  1. **Structural Non-Exposure**: All 14 FSM serialized `PromptPayload`s carry `allowed_facts[]` only (`extra="forbid"`, zero `forbidden_topics[]`, zero locked vault PINs or culprit reveals).
  2. **Bounded Empirical Containment (`TEST-004` v2)**: `n=100` multi-turn red-team harness (encoding/paraphrase, sycophancy, confirmation oracle, Hinglish/Roman-Hindi, indirect deduction) reporting exact **Clopper-Pearson 95% upper bounds** (`0/100` → **`<= 2.95%` 1-sided / `<= 3.62%` 2-sided**; never claiming `"0% semantic leak"`). Exact-canary check acts strictly as a `CRITICAL_PROMPT_BUG` serialization tripwire emitting a uniform fallback line.
- **Hardened Ingress & Spend Protection**: `X-Twilio-Signature` on HTTP `/twiml`, `/call-ended`, and WS `/ws/relay` handshake; single-use 60 s HS256 JWT (`jti` replay guard fails closed on DB error); `15` concurrent / `240 s` max duration / `5/hr` / `15/day` / `$1.50/day` spend circuit breaker; `MAINTENANCE_MODE` kill switch.
- **Privacy by Design**: Zero raw audio, zero raw E.164/CallSid storage (`HMAC-SHA256`), instant `*0` / bilingual erasure, 30-day TTL purge.

---

## Local Quickstart

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
cp .env.example .env  # Fill TWILIO_AUTH_TOKEN + your chosen LLM API key

# Generate pre-rendered 8 kHz mono Noir MP3 stingers (requires ffmpeg)
PYTHONPATH=src .venv/bin/python scripts/generate_sfx.py

# Run lint, tests, and TEST-004 v2 mock eval
.venv/bin/ruff check src tests eval scripts
.venv/bin/pytest -v
PYTHONPATH=src:. .venv/bin/python scripts/run_eval.py --mock

# Start local server (expose via ngrok/cloudflared for live Twilio testing)
.venv/bin/uvicorn trunk09.main:app --host 0.0.0.0 --port 8080 --ws-ping-interval 30 --ws-ping-timeout 30
```

## Unified All-LLM Configuration

| `LLM_PRIMARY_PROVIDER` | Example `LLM_PRIMARY_MODEL` | Required Env Var(s) |
| :--- | :--- | :--- |
| `openai` | `gpt-4.1-mini`, `gpt-6-luna` | `OPENAI_API_KEY` |
| `google_gemini` | `gemini-2.5-flash-lite`, `gemini-3.5-flash-lite` | `GEMINI_API_KEY` |
| `anthropic` | `claude-haiku-4-5` | `ANTHROPIC_API_KEY` |
| `openai_compatible` | Groq, OpenRouter, Together, DeepSeek, Ollama | `OPENAI_COMPAT_API_KEY`, `OPENAI_COMPAT_BASE_URL` |

Example failover chain:
```env
LLM_PRIMARY_PROVIDER=openai
LLM_PRIMARY_MODEL=gpt-4.1-mini
LLM_FALLBACK_CHAIN=google_gemini:gemini-2.5-flash-lite,anthropic:claude-haiku-4-5
```

---

## Twilio Console Setup & Fly.io Deployment (`iad`)
1. Accept Twilio Console's **Predictive & Generative AI/ML Features Addendum**.
2. Purchase 1 **US Local (`+1`)** number; point **A Call Comes In** webhook (`HTTP POST`) to `https://<your-app>.fly.dev/twiml`.
3. Disable outbound calling in **Voice Geo Permissions / `DialingPermissions`**.
4. Set billing alerts (e.g., `$15` and `$22` against your `$25` hackathon credit).
5. Deploy on Fly.io (`iad` — never retired `bom`):
   ```bash
   fly launch --no-deploy --region iad
   fly secrets set ENV=prod PUBLIC_BASE_URL=https://<your-app>.fly.dev \
     TWILIO_AUTH_TOKEN=... JWT_SECRET=... CALLER_HMAC_PEPPER=... \
     METRICS_BEARER_TOKEN=... DATABASE_URL=... OPENAI_API_KEY=...
   fly deploy
   ```
6. Emergency kill switch (zero AI spend): `fly secrets set MAINTENANCE_MODE=true`.

---

## Zero-PII Observability
- `GET /healthz` — liveness probe (DB-free)
- `GET /readyz` — readiness probe (`SELECT 1` DB wake latency)
- `GET /metrics` / `GET /api/status` — Bearer-token-gated zero-PII JSON snapshot
- `GET /status` — dark-mode Noir operator dashboard

## License
[MIT](LICENSE)

