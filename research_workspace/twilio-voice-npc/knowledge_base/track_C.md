# Track C: Practitioner Engineering, Python FastAPI, Hindi/English Voice Stacks, Cloud WebSockets & TCO

- **Problem Slug**: `twilio-voice-npc`
- **Track**: C (Production Practitioner — SDKs, Providers, Cloud, State & Unit Economics)
- **Date**: 2026-12-22
- **Constraints**: Python (FastAPI); Hindi + English + Hinglish code-switching ONLY; `$25` Twilio credit + `<$20/mo` cloud & AI APIs; 10–50 concurrent live calls; Mystery/Noir/ARG hotline.
- **Evidence Status**: All `S-301..S-325` entries are derived from `search_web` snippets (`full_text_checked: false`, `verification_status: "unverified"`). Vendor pricing/latency claims are tagged `[VENDOR-REPORTED]`. All load-bearing numbers require Gate 2 primary-page verification.

---

## 1. Search Funnel Summary

| Round | Query Focus | Searches Run | Primary Output |
| :--- | :--- | :---: | :--- |
| Batch 1 (Wide) | `twilio-agent-connect-python`/CR issues, Twilio pricing, LLMs, STT, TTS, S2S | 6 | Broad landscape & pricing anchors |
| Batch 2 (Narrow) | Official `twilio.com` pricing, GitHub repos, Cloud WebSockets, DB free tiers, Pipecat/LiveKit/FastRTC, `sarvam.ai` | 6 | Official docs, Indic stack & infra matrix |
| Batch 3 (Verify) | Official `openai.com`, `twilio.com` Hindi/`multi`/audio tags, `fly.io` `bom`, `cloud.google.com` Cloud Run | 4 | Exact pricing & WebSocket timeout limits |
| Batch 4 (Gap) | Twilio US number rental ($1.15/mo) & `elevenlabs.io` Flash v2.5 / v3 specs | 2 | Fixed monthly rental & Hindi TTS latency |
| **Total** | | **18** | **25 curated sources (`S-301..S-325`), 35 claims (`EV-301..EV-335`)** |

---

## 2. OSS / SDK Reality Check: Twilio Voice Stack & Python Frameworks

### 2.1 `twilio-agent-connect-python` & ConversationRelay (`EV-301`–`EV-305`, `EV-309`–`EV-310`)
- **SDK Scope**: `twilio/twilio-agent-connect-python` `[VENDOR-REPORTED]` (`S-301`, `EV-301`) orchestrates AI backends (AWS Bedrock, Azure AI, Google Vertex AI/Agent Engine, OpenAI) and exposes a **ConversationRelay-only mode** covering TwiML, WebSockets, and callbacks before adopting heavier orchestrator/memory layers. Releases `v2.3.0+` shifted conversation lookups to the WebSocket handshake/setup phase to cut initial TTFB (`S-302`, `EV-302`).
- **Known Practitioner Pain Points & Edge Cases**:
  1. **Barge-In TTS Buffer Overflow** (`S-303`, `EV-303`): Callers frequently report **1–3+ seconds of stale TTS audio** continuing after interruption when custom adapters fail to emit an explicit `clear` event back down the socket on `playback_interrupt` / interrupt events.
  2. **Unconditional Channel Instantiation** (`S-304`, `EV-304`): Early connector sub-packages initialized SMS/chat channels unconditionally, creating friction for clean voice-only deployments.
  3. **WebSocket Reconnection & State Loss** (`S-305`, `EV-305`): Network drops across long calls require explicit reconnection and session-state restoration (documented in Twilio PS's `RECONNECTION_README.md`).
  4. **Async HTTP Concurrency**: Python `AsyncTwilioHttpClient` historically surfaced race conditions under concurrent requests; FastAPI + Uvicorn async handlers should avoid blocking calls and isolate per-call state.
  5. **Debugging Opacity** (`S-325`, `EV-335`): ConversationRelay offloads STT/TTS/interruption signaling behind one WebSocket, accelerating MVP velocity but making audio artifacts and turn-taking tuning harder to inspect.
- **Hindi + Hinglish Inside ConversationRelay** (`S-309`, `EV-309`, `EV-310`) `[VENDOR-REPORTED]`:
  - Supports `hi-IN` and dynamic switching via Deepgram `language="multi"` (returning per-utterance `"lang"` tags like `"hi"`/`"en"`) plus `<Language code="hi-IN"/>` / `<Language code="en-US"/>` hints.
  - **No SSML on ElevenLabs v3/v4**: Modern ElevenLabs models in ConversationRelay drop SSML (`<speak>`, `<break>`, `<prosody>`) and require **audio tags** instead — a critical constraint for whispered Noir pacing.

### 2.2 Community Python Orchestrators (for Media Streams) (`S-325`, `EV-334`)
| Framework | Mental Model | Telephony Fit | Barge-In / Latency Control | DX Verdict for Solo Hackathon |
| :--- | :--- | :--- | :--- | :--- |
| **Twilio ConversationRelay** | Managed single-WS bridge | Native Twilio TwiML | Twilio-managed interruption events; less inspectable | Fastest MVP, **expensive on `$25` credit (`~303 min` cap)** |
| **Pipecat** (OSS) | Async Frame-Processor Pipeline | Transport-agnostic (Twilio Media Streams WS) | Fine-grained VAD/queue cancel, swap Sarvam/Deepgram/ElevenLabs freely | **Best Python fit for Media Streams** |
| **LiveKit Agents** (OSS) | WebRTC Rooms + Participants | SIP trunking / SFU required | Strong native VAD & turn detection | Higher infra overhead than raw WS for a solo build |
| **FastRTC** (OSS) | Gradio-style rapid WebRTC | Browser/local-first | Basic async handlers | Great for prototypes, weak for PSTN telephony |

---

## 3. Low-Latency Bilingual (English + Hindi + Hinglish) Provider Comparison

### 3.1 LLMs for Noir Roleplay & Deterministic Tool Calling
*Note: Devanagari Hindi typically consumes **~2× more tokens/word** than Latin English; our TCO assumes 2,000 input / 240 output tokens per Hinglish minute (vs 1,500 / 120 English).*

| Model / Host | Input ($/1M) | Cached In ($/1M) | Output ($/1M) | Speed / TTFT | Est. $/min (Hinglish) | Fit & Caveats |
| :--- | :---: | :---: | :---: | :--- | :---: | :--- |
| **OpenAI `gpt-4o-mini`** `[VENDOR]` (`S-310`, `EV-311`) | $0.15 | $0.075 | $0.60 | Fast | **$0.00044** | Ultra-cheap; decent Hinglish, slightly weaker complex instruction adherence than 4.1-mini |
| **OpenAI `gpt-4.1-mini`** `[VENDOR]` (`S-310`, `EV-312`) | $0.40 | $0.10 | $1.60 | Low latency | **$0.00118** | **Top pick**: strong structured output/tool calling for Mystery state machine |
| **Google Gemini 2.5 Flash** (`S-311`, `EV-314`, GL-2) | $0.30 | $0.03* | $2.50 | ~620ms p50 TTFT | **$0.00120** | Strong multilingual/Hindi fluency; verify exact pricing/TTFT vs `ai.google.dev` at Gate 2 |
| **Cerebras Llama 3.1 8B / 3.3 70B** (`S-312`, `EV-315`) | $0.10 / $0.85 | — | $0.10 / $1.20 | 2,000–3,000+ tok/s | $0.00022 / $0.00199 | Blazing throughput; Hinglish Noir quality unbenchmarked (needs bake-off) |

*Note on Anthropic Claude Haiku*: One batch-1 search returned an uncorroborated `Haiku 5.5` pricing snippet ($0.10/$0.50); excluded from the ledger pending direct `anthropic.com` verification.

### 3.2 STT Providers (Streaming over 8 kHz PSTN)
| Provider / Model | Rate ($/min) | Hindi & Hinglish Code-Switching | Telephony / 8 kHz Readiness | Key Risk / Note |
| :--- | :---: | :--- | :--- | :--- |
| **Sarvam AI Saaras / Saarika** `[VENDOR]` (`S-314`, `EV-318`) | **~$0.0060** (₹0.49/min; ₹0.59 w/ diarization) | Purpose-built for Indic languages & heavy Hinglish mix | Explicitly engineered for 8 kHz telephony | Verify international billing/latency from US Twilio edge vs India |
| **Deepgram Nova-3 (Multilingual)** `[VENDOR]` (`S-313`, `EV-316`, `EV-317`) | **$0.0077–$0.0092** (batch $0.0043–$0.0048) | Native 10-language real-time code-switching incl. Hindi + English | First-class Twilio CR & Media Streams support | Check exact `hi-IN` vs `multi` accuracy on noisy PSTN |
| **Google Cloud Chirp 3** `[VENDOR]` (`S-315`, `EV-321`) | $0.0160 standard ($0.0030 dynamic batch) | 85+ languages/locales, auto language ID | Good global acoustic robustness | **~2× cost** of Sarvam/Deepgram streaming |
| **OpenAI `gpt-4o-transcribe`** (snippet only) | ~$0.0045–$0.0060 | Strong contextual slang/transliteration | Primarily turn-based / chunked | Higher streaming complexity & latency vs Deepgram/Sarvam |

### 3.3 TTS Providers (Expressive Noir Character Voices)
| Provider / Model | Rate ($/1k chars) | Est. $/min (450 chars) | Hindi/Hinglish & Expressiveness | Latency `[VENDOR]` |
| :--- | :---: | :---: | :--- | :--- |
| **Sarvam AI Bulbul V4 Flash** (`S-314`, `EV-319`, `EV-320`) | **~$0.024** (₹2.00/1k; V3 ₹3.00) | **$0.0108** | Native Hinglish, emotion control, 8 kHz telephony; ₹100 free signup credit | Sub-250ms TTFB |
| **ElevenLabs Flash v2.5** (`S-316`, `EV-322`) | $0.040 | $0.0180 | 32 langs incl. Hindi (**Devanagari best**); crisp real-time acting | ~75ms |
| **ElevenLabs Eleven v3** (`S-316`, `EV-323`) | $0.080 | $0.0360 | 70+ langs + **audio/emotional tags** (whispers, sighs, dramatic Noir delivery) | Higher (creative tier) |
| **Cartesia Sonic** (`S-317`, `EV-324`) | Pro $5/mo (100k credits = 222.2 min @ 450 chars/min, or ~133 min continuous @ 750 chars/min) | $0.0225/min @ 450 chars/min ($0.0376/min @ 750) | Native Hindi + Hinglish; Free 20k chars (non-commercial) | Sub-90ms |
| **Amazon Polly (Aditi/Kajal)** (`S-318`, `EV-325`) | $0.004 Std / $0.016 Neural / $0.030 Gen | $0.0018–$0.0135 | Basic Hindi/en-IN; **weak emotional acting** for Noir NPC | Low |

### 3.4 Native Speech-to-Speech (S2S)
| Provider / Model | Published Token Pricing | Effective $/min (Real-World) | Key Strength / Risk |
| :--- | :--- | :--- | :--- |
| **Gemini Live API** (`S-319`, `S-320`, `EV-326`, `EV-327`) | ~$3/1M audio in (~$0.005/min), ~$12/1M audio out (~$0.018/min) | **$0.030–$0.070/min** (5–15 min calls) | Re-processes prior turns every turn — long calls spike cost sharply! |
| **OpenAI `gpt-realtime-2.1-mini`** `[VENDOR]` (`S-310`, `EV-313`) | $10/1M audio in ($0.30 cached), $20/1M audio out; $0.60/$2.40 text | ~$0.02–$0.05/min (depends on caching & speech ratio) | Check deprecation dates of legacy `gpt-realtime-mini` (early 2027) |

---

## 4. Exact Per-Minute TCO Models (Two Separate Budget Buckets!)

**Critical Hackathon Insight**: The budget is split into **two non-fungible buckets**:
1. **Twilio Credit Bucket**: `$25.00` total (`$1.15/mo` US local number rental leaves **`$23.85`** for voice minutes).
2. **Cloud + AI API Bucket**: `<$20.00/mo` (`$2.19/mo` Fly.io `shared-cpu-1x` 256MB leaves **`$17.81/mo`** for LLM + STT + TTS/S2S).

**Per-Minute Usage Assumptions**: Full 1.0 min billed for Twilio/STT; 450 NPC chars/min (~30s speech); Hinglish LLM tokens = 2,000 input + 240 output per minute (`gpt-4.1-mini` = `$0.00118/min`); Neon Postgres Free Tier = `$0.00/mo`.

| Stack | Twilio Bucket ($/min) | AI Bucket ($/min) | Combined ($/min) | 300 min (AI+Fly / Total*) | 600 min (AI+Fly / Total*) | 1,000 min (AI+Fly / Total*) | Max Min on $25 Twilio | Max Min on $20 AI+Cloud | **Effective Hard Cap** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A1. ConversationRelay (assuming bundled STT/TTS)** + `gpt-4.1-mini` | $0.0785 | $0.0012 | $0.0797 | $2.55 / $27.25 | $2.90 / $51.15 | $3.37 / $83.02 | **303 min** | 15,042 min | **303 min** ❌ |
| **A2. ConversationRelay (if ElevenLabs billed separately)** + `gpt-4.1-mini` | $0.0785 | $0.0192 | $0.0977 | $7.95 / $32.65 | $13.70 / $61.95 | $21.37 / $101.02 | **303 min** | 928 min | **303 min** ❌ |
| **B1. Media Streams + Sarvam Saaras + `gpt-4.1-mini` + Bulbul V4 Flash** | **$0.0129** | **$0.0180** | **$0.0309** | **$7.59 / $12.61** | **$12.98 / $21.87** | $20.17 / $34.22 | **1,848 min** | **990 min** | **990 min** ✅ |
| **B2. Media Streams + Deepgram Nova-3 (high-end $0.0092) + `gpt-4.1-mini` + ElevenLabs Flash v2.5** | $0.0129 | $0.0284 | $0.0413 | $10.71 / $15.73 | $19.22 / $28.11 | $30.57 / $44.62 | 1,848 min | 627 min* | **627 min** (662 min @ $0.0077) |
| **C. Media Streams + Gemini Live (arith. mid $0.050/min; range $0.03–$0.07)** | $0.0129 | $0.0500 | $0.0629 | $17.19 / $22.21 | $32.19 / $41.08 | $52.19 / $66.24 | 1,848 min | 356 min | **356 min** ⚠️ |

*\*Total includes `$1.15` number rental + `$2.19` Fly.io compute. Uses unrounded `gpt-4.1-mini` = `$0.001184/min` (rounding to displayed `$0.0012` drifts `+$0.01–$0.02` over 600–1,000 min). Note: Deepgram Nova-3 low-end `$0.0077/min` stretches Stack B2 to `662 min`. ConversationRelay (`A1`/`A2`) caps Twilio credit at `303 min` (`~101` 3-min calls), which IS viable for low-volume judging while offering superior managed turn-taking + ElevenLabs v4 acting tags (see ADR-001 steelman).*
- **Key Takeaway**: **Stack B1 (`Media Streams + Sarvam`)** yields **3.3× more total callable minutes** than ConversationRelay (`990 min` vs `303 min`) while staying inside both budget ceilings up to ~990 min/mo! **Stack B2** (`Deepgram + ElevenLabs Flash`) is viable up to ~627 min/mo if Sarvam latency from US Twilio edge proves too high. **ConversationRelay (`A1/A2`)** exhausts the `$25` Twilio credit after only **~303 minutes** — risking silent failure during judge testing if a public number gets shared.
- *Unverified Billing Caveat*: Confirm in Twilio Console whether ConversationRelay's `$0.07/min` strictly bundles ElevenLabs TTS or bills BYO ElevenLabs separately (difference between `A1` and `A2`).

---

## 5. Cloud Hosting Matrix for Long-Lived FastAPI WebSockets (`<$20/mo`)

| Platform | Monthly Cost (Always-On) | Free Tier Catch | WebSocket Timeout / Idle Limit | Mumbai (`bom` / `asia-south1`) | Verdict for Hackathon NPC |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Fly.io** `[VENDOR]` (`S-321`, `EV-328`, `EV-329`) | **~$2.19/mo** (`shared-cpu-1x`, 256MB) + $0.15/GB vol | No free tier; pure per-second billing | **No proxy idle timeout or duration cap** (app pings recommended) | Yes (`bom`, egress $0.12/GB) | **#1 Recommended** — zero cold starts, long WS safe, fits US (`iad`) or India (`bom`) |
| **Google Cloud Run** `[VENDOR]` (`S-322`, `EV-330`, `EV-331`) | Free tier covers spiky traffic; `min-instances=1` bills **24/7** | Cold start unless `min-instances>=1` | **5 min default, 60 min max**; forces reconnect >60 min | Yes (`asia-south1`) | Viable #2 (use 60-min timeout + reconnect; watch 24/7 bill if warm) |
| **Railway** (`S-323`, `EV-332`) | Usage-based + plan fee (no permanent free tier) | Trial credit only | Native persistent container WS | Limited vs Fly/GCP | Good DX fallback; monitor egress/RAM spend |
| **Render** (`S-323`, `EV-332`) | Starter **~$7/mo** | **Free tier spins down after 15 min idle (~1 min cold start!)** | Native WS on paid tier | Singapore/US regions | Paid Starter OK; **Free tier is unsafe for cold-calling judges** |

*Edge Routing Note*: If using a US Local Twilio number (`$1.15/mo`, `$0.0085/min`), deploy FastAPI in **US-East (`iad` on Fly.io)** next to Twilio's Ashburn edge to minimize PSTN→WS RTT; only place compute in `bom` if Twilio traffic terminates via `sg1`/India or Sarvam STT/TTS dominates RTT.

---

## 6. Database / State / Memory Layer (`<$20/mo` / Free Tier)

| Option | Free Tier / Cost | Persistence Across Deploys | Cold Start / Latency | Concurrency (10–50 Calls) | Caveats |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Neon Postgres** `[VENDOR]` (`S-324`, `EV-333`) | **$0/mo** (1 GB, 100 CU-hrs/mo) | Durable managed Postgres | **1–3s wake** after 5 min idle; low ms warm | Excellent (connection pooling) | Warm connection on WS `start`/`setup` event (mirrors `EV-302`!) |
| **Supabase Postgres** (supplementary search finding*) | $0/mo (500 MB, shared Nano) | Durable Postgres | Always-on until paused | Good (50–60 conn pool) | **Auto-pauses after 7 days idle** — dangerous if judge tests late |
| **Upstash Redis** (supplementary search finding*) | $0/mo (250 MB, 500k cmds/mo) | In-memory durable KV | ~1–5ms REST/TCP | Very high (10k cmd/s) | Ideal companion for rate-limiting, spend caps & active call locks |
| **SQLite (WAL) + Litestream** (supplementary search finding*) | $0 OSS + pennies S3/R2 | WAL streamed to object storage | Microseconds (in-process) | Fine for 10–50 calls on single VM | Single-writer constraint locks horizontal scaling (>1 Fly machine) |

*\*Mentioned from Batch 2 search results; not assigned dedicated `S-3XX` slots due to Track C `max S-325` block.*

---

## 7. Key Gaps, Risks & Recommended Spikes
1. **Twilio ConversationRelay TTS Bundling Ambiguity**: Verify in Twilio Console whether `$0.07/min` includes ElevenLabs Flash/v3 or triggers separate ElevenLabs billing.
2. **Sarvam AI US-East↔India Latency & International Billing**: Measure actual p50/p95 round-trip latency of Sarvam Saaras + Bulbul V4 Flash from Fly.io `iad` vs `bom` with a real Twilio US local number.
3. **Hindi/Hinglish Real-World Bake-Off**: Vendor benchmarks (Deepgram Nova-3, Sarvam, ElevenLabs Devanagari, Cartesia Sonic) lack independent 8 kHz μ-law noisy Hinglish Noir evals — run a 20-utterance Hinglish PSTN bake-off during Sprint 0.
4. **LLM Provider Verification**: Verify Gemini 2.5 Flash official pricing/TTFT (`ai.google.dev`) and Anthropic Haiku current tier (`anthropic.com`), plus active `gpt-realtime` model IDs & deprecation windows before finalizing ADR.
5. **Snippet-Only Provenance**: All 25 sources (`S-301..S-325`) have `full_text_checked: false` and require Gate 2 primary-page verification for load-bearing claims.
