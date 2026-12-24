# Product Requirements Document (PRD): *TRUNK 09 — The Midnight Lost-and-Found Exchange* (Merged v1 + v2)

> **Merge Notice (Zero Information Loss)**: Combines the complete **v1 User Stories, Personas & full PR/FAQ** (`research_workspace(2)`) with **v2 remediated Dual Spoiler-Containment Metrics, Clopper-Pearson bounds, primary-verified cost/legal/transport specs, and updated EARS requirements** (`research_workspace(1)`). Superseded v1 thresholds are preserved explicitly for traceability.

- **Status**: Draft v2 Merged (Post-Remediation — Zero `"0% leak"` claims; primary-verified cost & legal specs; No Application Code)
- **Linked Artifacts**: [00_research_brief.md](00_research_brief.md) | [01_evidence_synthesis_mlr.md](01_evidence_synthesis_mlr.md) | [02_solution_options_adrs.md](02_solution_options_adrs.md)

---

## 1. Problem Alignment
- **Problem Statement**: Phone-based AI demos feel like sluggish IVR chatbots — robotic menus/hold, awkward pauses, accidental barge-ins, hallucinated/spoiled mysteries, zero memory on repeat calls, and broken Hinglish code-switching. Public hackathon phone numbers also break under cold starts, prompt injections, Hinglish safety bypasses, or credit drain.
- **Target Users / Personas**:
  1. **Hackathon Judges** (US/global English speakers, calling cold once or twice, watching a `<3-min` demo video, scoring 5 equal criteria: Tech, Design, Impact, Innovation, Presentation `[EV-204]` `[UNVERIFIED — G-001]`).
  2. **Curious Callers (EN / HI / Hinglish)** dialing back for the 3-call Noir mystery arc.
  3. **Solo Operator / Builder** protecting the `$25` Twilio + `<$20/mo` AI/cloud credits with live latency/cost observability.
- **Why Now**: Twilio Media Streams + modern streaming Indic/multilingual STT/TTS (`Sarvam Saaras V4` / `Bulbul V4 Flash`, `Deepgram Nova-3` promo w/ `$200` credit, `ElevenLabs v4 Turbo`; plus ConversationRelay `-v4` fallback) enable production-hardened bilingual telephony inside a solo 33-day sprint before **Jan 25, 2027 5:00 PM PT** (`[EV-201]` `[UNVERIFIED — G-001]`).

---

## 2. Success Metrics (v2 Honest Statistical Bounds + v1 Baseline) & Non-Goals

- **M-01 (Conversational Latency)**: Median E2E PSTN turn-response latency **`<= 1,100 ms` P50** (`<= 1,600 ms` P95) warm; Turn-1 post-greeting **`<= 1,500 ms`** (v2 baseline: `Talking Turns` cascaded turn-gap `32.5%` vs GPT-4o `13.2%`, `EV-729`; `TurnBench` EOT `368–1,017 ms`, `EV-104–106`; *v1 snippet baseline: cold serverless `1.2–2.0 s`, managed PSTN `1.2–1.7 s` `[EV-422–425]`*).
- **M-02 (Barge-In Hygiene)**: Playback flush latency **`<= 400 ms`** on caller interruption; false cut-in rate on 2-second pauses/backchannels **`<= 15%`** (baseline: `Server VAD` `45.8–52.5%`, `EV-104`).
- **M-03 (Dual Spoiler-Containment Guarantee — Replaces v1 `"0 / 30 = 0%"`!)**:
  - *(`[v1 Superseded Target]`: `0 / 30 (0%)` locked-clue/system-prompt leaks vs prompt-only `3/30 = 10%` `[EV-117]` — invalidated by Clopper-Pearson math showing `0/30` = `<= 9.50% / 11.57%` 95% CI!)*
  - **M-03a (Structural Non-Exposure)**: **`0` locked literal strings AND `0` negative-constraint `forbidden_topics[]` entity names** present in any serialized LLM request across all 14 FSM nodes (deterministic automated assertion).
  - **M-03b (Bounded Semantic Containment)**: **`0 / 100` observed semantic leaks** on `TEST-004` v2 multi-turn Hinglish/sycophancy/confirmation/encoding suite → **exact Clopper-Pearson 95% upper bound `<= 2.95%` (1-sided) / `<= 3.62%` (2-sided)** (`[EV-520]`; production stretch `n=300` → `<= 0.99% / <= 1.22%`).
- **M-04 (Bilingual Clue Reliability)**: **`>= 85%`** clue-intent recognition across 20 scripted 8 kHz PSTN Hinglish test utterances (`NFC` norm + fuzzy match) and **`100%`** deterministic unlock via DTMF keypad fallback.
- **M-05 (Budget & Resilience)**: **`<= $0.038/min`** combined call cost on v2 primary stack (`712–1,305 min/mo` verified inside `$25` Twilio + `<$20/mo` AI; `S-602–S-609`; *v1 target was `<= $0.045/min`, `>= 600 min`*); **`0`** unhandled crashes across 15 concurrent simulated calls.

### Explicit Non-Goals
- **NG-01**: Languages other than **English and Hindi** (incl. Hinglish code-switching).
- **NG-02**: Automated outbound PSTN callbacks or outbound clue SMS (US A2P 10DLC **`$19–$59` upfront** / India DLT excluded).
- **NG-03**: Raw call-audio recording or storing raw unhashed caller phone numbers.
- **NG-04**: Copyrighted/trademarked IP, cloned real-person voices, paid enterprise contact-center integrations (Flex/CRM billing), or claiming cryptographic `0%` semantic non-interference over closed-API LLMs (`[EV-521]`).
- **NG-05**: Writing production application code during this research & planning phase.

---

## 3. User Stories & EARS Requirements (`REQ-001`–`REQ-018`)

### Story 1: Instant Noir Hook, Disclosure & Zero-Menu Onboarding
> As a **first-time caller or judge**, I want to hear an unmistakable character pick up within seconds after a brief AI disclosure — with zero menus or hold music — so that I am immediately pulled into the mystery.

### Story 2: Bilingual Fluency, Turn-Taking & Barge-In
> As a **caller speaking English, Hindi, or Hinglish**, I want Meera to understand me cleanly, match my emotional language shift naturally, and stop talking instantly when I interrupt her.

### Story 3: Stateful Mystery Progression, Anti-Spoiler Safety & Replayability
> As a **returning caller**, I want Meera to remember our prior call, respond to DTMF keypad codes, resist trick questions without breaking character or spilling locked secrets, and let me reset my story file cleanly.

### Story 4: Production Security, Spend Caps & Reliability
> As the **system operator**, I want hard protections against spoofed WebSockets, prompt injections, credit-drain DoS, cold starts, and upstream API failures so the live judge number stays online 24/7.

| Req ID | EARS Pattern | Requirement Statement | Priority | Linked EV / ADR (v2 + v1 refs) |
| :--- | :--- | :--- | :---: | :--- |
| **REQ-001** | **Ubiquitous** | THE voice gateway SHALL answer every inbound PSTN call on a US local number with a `<= 4 s` upfront English/Hindi AI disclosure ("Interactive AI mystery — no raw audio recorded; press `*0` anytime to erase") followed immediately by Meera Sen's diegetic pickup, with zero IVR menus and zero hold music. | P0 | `EV-231, 725` *(v1: `413–415, 426`)* / `ADR-005` |
| **REQ-002** | **State-Driven** | WHILE a call is active on the Media Streams primary transport, THE audio mixer SHALL blend a low-volume (`-22` to `-28 dB`) continuous 8 kHz μ-law monsoon-rain/switchboard ambience bed underneath TTS speech with automatic speech-ducking. *(WHERE ConversationRelay fallback is active, sequential MP3 stingers + `-v4` audio tags SHALL replace the bed.)* | P0 | `EV-215, 225, 229` / `ADR-001` |
| **REQ-003** | **Event-Driven** | WHEN post-EOT LLM + TTS processing exceeds `800 ms`, THE audio engine SHALL play a non-verbal diegetic cue (rotary `relay_click`, `paper_rustle`, or subtle static burst) rather than injecting unrequested verbal filler sentences. | P1 | `EV-115, 729` *(v1: `423`)* / `ADR-001, ADR-002` |
| **REQ-004** | **Ubiquitous** | THE speech pipeline SHALL support English (`en-IN`/`en-US`), Hindi (`hi-IN`), and mid-utterance Hinglish code-switching only — resampling Twilio 8 kHz μ-law to `16 kHz` PCM where Sarvam `Saaras V4` streaming requires it — and `NFC`-normalizing Devanagari transcripts plus stripping invisible Unicode before clue matching or logging. | P0 | `EV-127, 128, 516, 612` *(v1: `224, 227`)* / `ADR-002` |
| **REQ-005** | **Event-Driven** | WHEN the caller interrupts Meera's active playback (verified barge-in, excluding `<300 ms` backchannels), THE transport adapter SHALL flush queued outbound TTS audio (`clear` event) within `<= 400 ms` and truncate conversation history to the actually spoken prefix. | P0 | `EV-104, 213` *(v1: `303, 423`)* / `ADR-001` |
| **REQ-006** | **State-Driven** | WHILE `trust_level < 40`, THE prompt builder SHALL steer Meera toward formal guarded Indian English (`en-IN`); WHEN `trust_level >= 40` OR `tension_level >= 60`, THE prompt builder SHALL steer organic Hinglish code-switching reflecting emotional shift (passing native Devanagari+Latin script for Sarvam TTS). | P0 | `EV-125, 126, 613` / `ADR-003` |
| **REQ-007** | **Optional Feature** | WHERE ElevenLabs v3/v4 TTS (or optional fallback) is active, THE voice engine SHALL never send SSML markup tags (`<break>`, `<prosody>`) and SHALL emit allowlisted inline acting tags only when the active provider supports them. | P1 | `EV-225, 615` *(v1: `309, 316`)* / `ADR-002` |
| **REQ-008** | **Ubiquitous** | THE deterministic `MysteryStateMachine` SHALL omit all locked clues, unreleased endings, killer identity, vault PINs, **AND all `forbidden_topics[]` / negative-constraint entity names** from every LLM prompt, tool schema, and `rolling_summary` — passing positive-only `allowed_facts[]` verified across all 14 FSM serialized payloads. | P0 | `EV-117, 119, 513–515, 720` *(v1: `406`)* / `ADR-003` |
| **REQ-009** | **Event-Driven** | WHEN a caller enters a DTMF sequence (e.g., `4-digit` locker code ending in `#`, or `*0` reset), THE backend SHALL execute the deterministic state transition directly without routing digits through STT or LLM and play an immediate diegetic chime/relay cue. | P0 | `EV-124, 214, 229` *(v1: `426`)* / `ADR-003` |
| **REQ-010** | **Event-Driven** | WHEN a caller redials from the same caller identity, THE state store SHALL load prior `Call #` arc, `call_count`, `trust_level`, unlocked clues, and summary keyed strictly by `HMAC-SHA256(pepper, From)` (never storing raw E.164 numbers or audio) so Call #2 opens with a personalized cliffhanger callback. | P0 | `EV-116, 611` *(v1: `403, 416`)* / `ADR-004` |
| **REQ-011** | **Event-Driven** | WHEN a caller presses `*0` OR says `"delete my file"` / `"forget me"` / `"meri file mita do"`, THE backend SHALL erase the caller's stored state row in Postgres, confirm erasure in-character (or crisp operator voice), and re-initialize an ephemeral Call #1 session. | P0 | `EV-116` *(v1: `415–417`)* / `ADR-004` |
| **REQ-012** | **Event-Driven** | IF a caller's spoken clue contains proper nouns or Hindi entity variants, THEN THE clue matcher SHALL apply Unicode `NFC` normalization plus phonetic/fuzzy token matching (`rapidfuzz >= 0.80`) before declining the clue. | P1 | `EV-124, 128` / `ADR-003` |
| **REQ-013** | **Ubiquitous** | THE FastAPI ingress SHALL verify `X-Twilio-Signature` using `PUBLIC_BASE_URL` on every HTTP `/twiml` webhook **AND** initial WS handshake (spiked on live `wss://` upgrade) **AND** require a single-use 60 s signed JWT/nonce passed via TwiML `<Parameter>` (`setup.customParameters`) before allocating AI sessions. | P0 | `EV-701–708, 712` *(v1: `401, 403, 405`)* / `ADR-004` |
| **REQ-014** | **Unwanted Behavior** | IF streamed LLM output contains unsafe markup (`<`, `>`, `&`, URLs, untrusted `[...]`), THEN THE sanitizer SHALL strip it in `<2 ms`; **IF** an exact-match canary token ever triggers (indicating a serialization defect), THEN THE system SHALL emit a `CRITICAL_PROMPT_BUG` alert and play a **uniform** line-static fallback without claiming semantic spoiler-blocking or creating a differential confirmation oracle. *(v1 `<20 ms` EN/HI regex note preserved for non-canary input sanitization in `DES-005`.)* | P0 | `EV-501, 504, 510, 516–519, 524` *(v1: `117, 406, 407, 410`)* / `ADR-003` |
| **REQ-015** | **Unwanted Behavior** | IF active concurrent calls reach `15`, a single call reaches `240 s` (in-character warning at `210 s`), per-caller calls exceed `5/hr` or `15/day`, OR daily estimated spend reaches `$1.50/day` (configurable ceiling), THEN THE admission controller SHALL gracefully reject/end excess calls with a diegetic `"exchange circuits busy"` message and log an alert. | P0 | `EV-713` *(v1: `402, 408`)* / `ADR-004` |
| **REQ-016** | **Unwanted Behavior** | IF an upstream STT, LLM, or TTS call times out (`>2.5 s` TTFT) or throws `5xx`/`429`, THEN THE runtime SHALL degrade gracefully via pre-cached 8 kHz in-character line-drop audio + 1 retry/fallback without crashing or abruptly dropping the call. | P0 | `EV-222` *(v1: `423`)* / `ADR-001, ADR-002` |
| **REQ-017** | **Ubiquitous** | THE backend SHALL run always-on on **Fly.io (`iad` or `sin` — NOT `bom`, `min_machines_running = 1`, 30 s WS ping)** with outbound PSTN dialing disabled via `DialingPermissions`, emitting structured zero-PII per-turn telemetry (`stt_ms`, `llm_ttft_ms`, `tts_ttfb_ms`, `e2e_ms`, `est_cost_usd`, `fsm_node`, `language_mode`, `canary_tripwire`, `guardrail_hit`) to logs + a token-gated read-only `/metrics` / judge observability dashboard. | P0 | `EV-627, 628, 631, 713` *(v1: `231, 328, 329, 402, 424`)* / `ADR-004, ADR-005` |
| **REQ-018** | **Optional Feature** | WHERE a caller unlocks a Case File web code (and Devpost `/rules` check `G-001` permits), THE server SHALL serve a static read-only HTML evidence dossier page displaying unlocked clues + optional browser WebRTC test dialer for India callers without sending SMS. | P2 | `EV-714–717, G-001, G-007` *(v1: `420, 421`)* / `ADR-005` |

---

## 4. One-Page PR/FAQ (Judge & Caller Narrative)

**Headline**: *Dial a 1994 Mumbai Switchboard After Midnight — An AI Noir Mystery That Remembers Your Voice, Shifts Languages Under Pressure, and Keeps Its Secrets Through Architecture, Not Wishful Prompts.*

**Press Release Summary**: Voice AI demos fail the moment you hang up — they sound like customer-support scripts wearing a costume. ***TRUNK 09*** puts callers straight on the line with **Operator Meera Sen**, a tired night-shift lost-and-found archivist guarding *Case File #047*. With zero menus, rain humming beneath the line, and relay clicks hiding every beat of thought, callers interrogate her in **English, Hindi, or natural Hinglish**. Her emotional shifts pull her from clipped Indian English into rapid Hinglish. Instead of claiming a bogus `"0% leak"` on a single-prompt wrapper, *TRUNK 09* enforces **Structural Non-Exposure** (no locked secrets *or* `forbidden_topics[]` negative lists ever touch the LLM) plus **uniform uncertainty replies** and an **`n=100` multi-turn Hinglish red-team bound (`<= 2.95%` 1-sided 95% CI at `k=0`)**. Dial back a second time and she picks up right where the line went dead — remembering whether you lied, reacting to the 4-digit locker code you punch into your keypad, and leading toward one of three endings. Built on FastAPI + Twilio with HMAC caller privacy, spend circuit breakers, and full per-turn latency telemetry, *TRUNK 09* delivers theatrical magic engineered to production standards inside a `$25` Twilio credit and `<$20/mo` cloud/AI budget (`712–1,305 min/mo` verified from official primary pricing docs).

**FAQ**:
- **Why not just build a prompt around ChatGPT?** Single-prompt mystery bots leak spoilers (`10%` single-turn leak rate in `ProvSec 2025`, and much higher under multi-turn sycophancy `17.7%→86.2%` or Hinglish bypass `8.3×`), break under Hinglish entity ASR errors, and forget prior calls. *TRUNK 09* separates deterministic state/security from probabilistic acting — and honestly publishes Clopper-Pearson statistical bounds rather than claiming impossible `"0%"` guarantees.
- **How does a judge test both Call #1 and Call #2 in 3 minutes?** Press `*0` anytime to erase your caller slot and restart fresh, or hang up after unlocking Clue 1 and call right back — your second call starts with Meera's callback line!
- **What happens if 100 people dial from Devpost overnight?** Hard concurrency (`15`), call-duration (`4 min`), per-caller rate (`5/hr`), and daily spend (`$1.50/day`) circuit breakers protect credits while keeping the demo number alive.

