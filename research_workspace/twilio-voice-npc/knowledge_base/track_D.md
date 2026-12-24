# Track D Knowledge Base: Counter-Evidence, Security, US/India Compliance, ARG/Noir Replayability & Past Hackathon Winners

- **Worker**: W-D (Skeptical Auditor + Adjacent-Field Expert + Judge Lens)
- **Date**: 2026-12-22
- **Locked Context**: Mystery / Noir / Interactive ARG Voice-First NPC on Twilio + Python/FastAPI; English & Hindi (including Hinglish code-switching) ONLY; budget `$25` Twilio credit + `<$20/mo` cloud/AI; inbound PSTN calling primary.
- **Provenance Caveat**: All 25 Track D sources (`S-401`–`S-425`) derive from `search_web` snippet summaries (`full_text_checked: false`, `verification_status: "unverified"`). P0 regulatory and quantitative claims require primary full-text checks at Gate 2.

---

## 1. Search Funnel & Source Profile

| Stage | Count | Notes |
| --- | ---: | --- |
| `search_web` queries executed | 14 | Batch 1: 8 broad; Batch 2: 6 primary-source drills |
| Curated sources archived (`sources/S-401.md`–`S-425.md`) | 25 | `GL-1`: 11 (gov/OWASP/Twilio/law firms), `GL-2`: 12 (benchmarks/security/ARG), `GL-3`: 2 (SO lead, demo) |
| Atomic claims logged (`ledger_track_D.jsonl`) | 32 | `EV-401`–`EV-432` (snippet-level provenance tagged explicitly) |
| Contradictions surfaced | 2 | Vendor sub-500 ms vs 1.2–1.7 s PSTN E2E (`EV-422`, `EV-423`, `EV-425`); TCPA "AI ban" headlines vs inbound exclusion (`EV-411`, `EV-412`) |

---

## 2. Public Hackathon Phone Number Threat Model & Mitigations

Publishing a live phone number on Devpost and GitHub immediately attracts scanners, pranksters, robocallers, adversarial judges, and WebSocket drain scripts. On a `$25` Twilio + `<$20/mo` budget, one runaway script can exhaust funds within an hour.

### 2.1 Telephony, WebSocket & Abuse Attack Surface

| Threat Vector | Blast Radius | Required Mitigation (Hackathon-Lean) | EV |
| --- | --- | --- | --- |
| **Unauthenticated WS Drain** | Direct `wss://<host>/ws` connections burn LLM/STT/TTS credits. Twilio lacks static IP blocks, so IP allowlisting fails. | **4-layer defense**: (1) strict `wss://` TLS, (2) verify `X-Twilio-Signature` on HTTP `Upgrade`, (3) bind `CallSid` + short-lived single-use JWT via TwiML `<Parameter>` (atomic nonce check), (4) edge rate limits (WAF only inspects handshake, not WS frames). | `EV-401`, `EV-403` |
| **Proxy URL-Rewriting Mismatch** | TLS termination (Fly.io/Cloud Run/Railway) exposes `http://`/`ws://` internally or mismatches trailing slashes, breaking HMAC checks. | Reconstruct exact URL from `PUBLIC_BASE_URL` env var (don't trust arbitrary `X-Forwarded-*`); test `wss://` vs `https://` parity and trailing slashes against Twilio's Python `RequestValidator`. | `EV-401`, `EV-404`, `EV-405` |
| **Toll Fraud / IRSF** | Exposed outbound `<Dial>`/Calls API routes calls to high-cost international premium numbers. | **Zero outbound dialing** in MVP; lock Twilio **Voice Geo Permissions** to approved countries only; enforce `<Dial timeLimit>` / `MaxCallDuration` (300–600 s). | `EV-402`, `EV-408` |
| **Long-Call Drain & Spam** | Silent or looping callers burn per-minute PSTN + AI credits. | **4-min hard cap** (in-character "battery dying" warning at 3:30); per-`From` rolling limit (e.g., 5/hr, 15/day); **global concurrent call cap** (15–20) + daily spend circuit breaker. | `EV-402`, `EV-408` |
| **Caller-ID Spoofing & State Leak** | Spoofed E.164 hijacks another player's story file or leaks concurrent state. | Store zero PII or real secrets. Key active sessions by `CallSid` and returning-player slots by HMAC-SHA256 hashed `From`; offer optional DTMF PIN for private arcs. | `EV-403`, `EV-406` |

### 2.2 OWASP LLM & Voice Prompt-Injection Surface

Under **OWASP Top 10 for LLM Applications (2025)** (`EV-406`, `EV-409`):
- **`LLM01:2025 — Prompt Injection`**: Spoken jailbreaks, roleplay framing ("pretend you're a dev terminal"), phonetic mimicry, or Hinglish code-switch confusion attempting to override character rules.
- **`LLM07:2025 — System Prompt Leakage`**: Extracting hidden character instructions or plot spoilers. OWASP warns **system prompts are not security controls** — secrets and spoiler gates must stay in deterministic Python code, not prompts.
- **SSML / TTS Markup Injection** (`EV-410`): Unsanitized `<break time="99s"/>` or `<audio src="...">` tags embedded in TTS output can cause call DoS or injected phishing audio.

### 2.3 Low-Latency Streaming Guardrails

Heavy secondary LLM-judge guardrails add **200–500 ms per turn** (`EV-407`). Use a 4-stage streaming stack instead:
1. **Input Pre-Filter (`<20 ms`)**: Normalize text and run regex/keyword checks (English + Romanized/Devanagari Hindi) for override/extraction attacks; deflect **in character** (*"Line mein ajeeb shor hai… seedha sawal poochho"*).
2. **State-Gated Context Isolation**: Omit locked clues, killer identity, and secrets from the LLM prompt until the Python state machine unlocks them (`EV-406`).
3. **Output SSML Sanitizer (`<2 ms`)**: Strip `<`, `>`, `&`, markdown, and URLs before sending text chunks to ConversationRelay / TTS (`EV-407`).
4. **Sliding-Window Audit (`3–5 words`)**: Scan streamed chunks for canary tokens/spoilers; abort TTS queue on match and trigger a diegetic static fallback.

---

## 3. US & India Legal / Regulatory Compliance Matrix (2024–2026)

> Architectural synthesis only, not legal advice.

| Rule / Jurisdiction | Core Mandate | Inbound Hackathon NPC? | Design Requirement | EV |
| --- | --- | --- | --- | --- |
| **US — FCC 24-17 (TCPA, Feb 8, 2024)** | Classifies AI-generated voices as "artificial or prerecorded voices"; mandates prior express consent (written for telemarketing) on **outbound** calls. | **NO for pure inbound**; YES if outbound callbacks added. | Keep MVP **100% inbound PSTN**. No automated outbound callbacks without prior consent. | `EV-411`, `EV-412` |
| **US — CA SB 1001 & Colorado AI Act** | CA SB 1001 bars misleading commercial/political bots (upfront disclosure = safe harbor). CO requires clear AI-interaction disclosure. | **Best-practice YES** (public number receives CA/CO calls). | Brief upfront AI disclosure in **first 3–5 s** (*"Interactive AI mystery line — speaking with an AI character"*). | `EV-413`, `EV-414` |
| **US — CIPA Two-Party Recording** | Requires **prior** all-party consent before recording/monitoring; generic notices may miss third-party AI transcription vendors. | **YES if recording or storing transcripts**. | Keep **raw audio recording OFF**. Disclose minimal state storage upfront + offer ephemeral opt-out (`"forget me"` / DTMF). | `EV-415` |
| **India — DPDP Act 2023 & Rules 2025 (G.S.R. 846(E), Nov 13, 2025)** | Core obligations roll out through May 13, 2027. **Rule 8** mandates erasing personal data (phone numbers, logs, transcripts) once purpose ends or consent is withdrawn; requires clear notice & easy withdrawal. | **YES** (India callers + Hindi support; strong engineering rigor). | HMAC-hash `From` numbers; bilingual EN/HI notice; `"delete my file"` / `"meri file mita do"` erasure; 30-day post-hackathon TTL purge (`EV-431`). | `EV-416`, `EV-417`, `EV-431` |
| **India — TRAI TCCCPR (2nd Amend., Feb 12, 2025) & DLT** | Bars 10-digit numbers for commercial outbound calls/SMS (140 promo / 160 service series); requires DLT registration (up to 2-yr disconnection penalty). | **Applies only to outbound/commercial SMS or calls**. | Avoid outbound India SMS/voice clues in MVP; keep clues inside the voice call. | `EV-418`, `EV-419` |
| **US — A2P 10DLC SMS (Twilio / TCR)** | Brand (~$4.50 Sole Prop / $46 Standard) + $15 vetting (~$20–25 upfront) + $1.50–$10/mo; **5–7 business days** approval; requires opt-in, privacy non-sharing clause, `STOP`/`HELP`. | **High budget/timeline trap** — consumes ~100% of `$25` Twilio credit. | **Defer outbound clue SMS** from P0 MVP; use spoken/DTMF case-file codes on an optional web page instead. | `EV-420`, `EV-421` |

---

## 4. Vendor Claims vs Independent Benchmarks & Failure Modes

### 4.1 The Sub-500 ms Myth on Live PSTN

Vendor pages often cite sub-200 ms TTS TTFB or "sub-500 ms" latency, measuring isolated APIs without carrier jitter, endpointing waits, or cold starts (`EV-422`, `EV-423`):
- **Isolated streaming TTS TTFB** (`EV-422`): ElevenLabs Turbo/Flash **150–191 ms**, Cartesia Sonic **250–284 ms**, Deepgram Aura 2 **~308 ms**.
- **Tuned custom telephony pipeline** (`EV-423`): PSTN/SIP RTT **35–90 ms** (up to **220 ms** proxied) + VAD/endpointing **150–300 ms** + streaming STT **90–220 ms** + LLM TTFT **150–380 ms** + streaming TTS **75–180 ms** = **~680–780 ms P50**, **1,150–1,300 ms+ P95**.
- **Live PSTN managed platforms** (`EV-422`, `EV-425`): **1.2–1.7 s median (P50)** and **1.8–2.3 s P95** (Retell/Telnyx **~1.2–1.3 s**, generic defaults **1.5–1.6 s**, poorly tuned DIY LiveKit/Pipecat **>1.5 s**).
- **Geography tax**: Routing India callers via US servers adds substantial TCP/WebSocket RTT; deploy close to Twilio media edge and AI endpoints.

**Recommendation**: Keep `<= 1.0 s` P50 as an engineering stretch goal **only with honest PSTN measurement** — publish actual E2E P50/P95 turn times and pair with diegetic latency masking so 700–1,400 ms pauses feel cinematic.

### 4.2 Production Failure Modes

1. **Cold-Start First-Turn Penalty** (`EV-424`): Scale-to-zero containers incur TLS/DNS handshakes, cold TTS sockets, and missing LLM KV-caches, pushing Turn 1 to **1,200–2,000 ms**. *Fix*: `min_instances >= 1` + warm persistent sockets during judging.
2. **Endpointing Goldilocks Trap** (`EV-430`): Low silence thresholds (~150 ms) cut off thinking callers; high thresholds (400–600 ms) add dead air. *Fix*: Semantic/prosodic turn detection.
3. **Barge-In Residue & Echo Loops** (`EV-423`): Flush playback queues in **<=350–400 ms** or the NPC shouts over interrupting callers; watch speakerphone echo feedback.
4. **Chunked Prosody Collapse**: Cutting LLM streams mid-clause hurts TTS pitch contours; chunk on punctuation/phrase boundaries.
5. **Backchannels & Hindi/Hinglish Transliteration** *(Gap)*: Independent benchmarks for `"mm-hmm"` false barge-ins and Devanagari/Romanized Hinglish TTS errors were not retrieved within budget; add an explicit prototype eval harness on 8 kHz μ-law PSTN calls.

---

## 5. Iconic Phone ARGs, Noir Replayability & Past Winners

### 5.1 Landmark Telephone Mechanics

- ***I Love Bees* (42 Entertainment, 2004)** (`EV-426`): Payphone calls from "The Operator" AI proved the power of a **first-10-seconds authenticity hook** (grit, urgency, zero IVR/hold music) and **intentional diegetic friction** (passcodes, degraded static). It also exposed the **ephemeral replayability paradox** (`EV-432`): static ARGs die once wikis spoil puzzles. Live AI NPCs solve this via per-caller stateful arcs.
- ***Call Me Ishmael*** (`EV-427`): Proves voice-only asynchronous archives create deep intimacy — inspiring an in-world "evidence locker" of unlocked whispered recordings.

### 5.2 Diegetic UX & Replayability Patterns (2–4 Min Calls)

| Pattern | Mechanism | Why It Wins Track 2 |
| --- | --- | --- |
| **Zero-Menu Cold Open (`0–10 s`)** | 3 s crisp AI/privacy notice → rain/switchboard click → character picks up mid-thought (*"Hello? kaun hai… wait, ye number kisne diya?"*). | Beats generic "Hi, I'm an AI assistant!" demos instantly. |
| **Latency Masking ("Bad Signal")** | Above ~800 ms, play pre-cached rotary click, pen scratch, or *"Ek second… file khol raha hoon"*. | Converts 1.3 s latency floors into noir atmosphere. |
| **DTMF Secret Codes** | Keypad presses (`*`, `#`, locker codes) trigger deterministic unlocks without noisy STT errors. | Tactile ARG magic + bilingual fallback reliability. |
| **Returning-Caller Memory & Reset** | HMAC-hashed `From` recalls prior clues + ends with a cliffhanger; DTMF `*0` resets file cleanly. | Judges calling twice experience both Call #1 & Call #2 memory. |

### 5.3 Hinglish Noir Differentiation & Past Hackathon Winners

Late-night **Mumbai / Old Delhi noir** (e.g., railway lost-and-found switchboard, midnight FM archive, basement clerk desk) turns **English + Hindi (Hinglish)** into a voice-only advantage: **code-switching itself signals emotion** (formal guarded English → rapid Hindi/Hinglish when rattled).

- ***Dial-a-Mystery* (Twilio Voice AI Hackathon demo)** (`EV-428`): Already implements live phone murder-mystery suspect interrogation. To stand out, Track 2 submission must lead on **production hardening, deterministic anti-spoiler state machine, measured PSTN latency/barge-in, returning-caller memory, and bilingual Hinglish immersion**.
- **ElevenLabs Conversational Hackathons** (`EV-429`): Winning demos pair expressive TTS voices with responsive interruption handling and tight character framing.

---

## 6. Track D Gaps & Cross-Track Handoffs

1. **Full-text check**: Confirm FCC 24-17, DPDP Rules 2025 Rule 8, TRAI TCCCPR 2025, and Twilio WS signature docs at Gate 2 (`full_text_checked: false` here).
2. **Hinglish / backchannel evals**: Cross-check Tracks A & C for Devanagari/Romanized Hinglish WER and `"mm-hmm"` false barge-in data; spike empirically on 8 kHz μ-law PSTN.
3. **Companion page vs SMS**: Confirm with Track B whether Devpost rules welcome a lightweight companion web case-file page (avoiding A2P 10DLC / DLT SMS blockers).
4. **CA SB 243 (companion chatbot laws)**: Out of 14-search budget; verify only if scope drifts beyond bounded mystery gameplay.
