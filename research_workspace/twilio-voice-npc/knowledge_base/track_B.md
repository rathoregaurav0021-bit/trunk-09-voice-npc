# Track B Knowledge Base: Official Twilio Voice Stack Docs, Agent Connect, ConversationRelay, Media Streams, SIP & Hackathon Rules

- **Worker**: Context Builder Worker W-B (Track B)
- **Date**: 2026-12-22
- **Scope**: Official Twilio Voice & Conversational AI documentation (retrieved full-text & SHA-256 archived), Deepgram multilingual code-switching docs, and Twilio Voice AI Hackathon Devpost rules/timeline.
- **Note on Vendor Claims**: All pricing, latency, and capability claims from `twilio.com`, `github.com/twilio`, and `developers.deepgram.com` are tagged `[VENDOR-REPORTED]` (`vendor_reported: true` in `ledger_track_B.jsonl`).

---

## 1. Search & Source Retrieval Funnel

| Stage | Count | Notes |
| :--- | :---: | :--- |
| Web searches executed (`search_web`) | **28** | Wave 1 (7 broad) + Wave 2 (7 domain-scoped) + Wave 3 (6 protocol/billing) + Wave 4 (3 Deepgram/play/pricing) + Wave 5 (2 billing FAQ) + URL discovery (3) |
| Direct URL fetches attempted (`sanitize_and_fetch.py`) | **26** | `S-201`..`S-225` (incl. 1 initial path retry) |
| Archived full-text sources (`full_text_checked: true`) | **20** | SHA-256 hashed official Twilio & Deepgram docs/pricing/README (`S-201`–`S-203`, `S-205`–`S-211`, `S-214`, `S-217`–`S-225`) |
| HTTP 404 (stale/guessed doc paths) | **4** | `conversationrelay/language-support`, `conversational-ai/pricing` (moved to `/products/conversational-ai/pricing`), `conversationrelay/voice-pricing`, `docs/conversational-ai/agent-connect` (moved to `/docs/conversations/agent-connect`) |
| HTTP 403 anti-bot challenge (`full_text_checked: false`) | **2** | `S-212` (`https://twilio.devpost.com/`), `S-213` (`https://twilio.devpost.com/rules`) — Cloudflare challenge; no bypass attempted; saved honest `search_web` snippet provenance |
| Atomic evidence claims logged (`ledger_track_B.jsonl`) | **37** | `EV-201` through `EV-237` (all `verification_status: "unverified"`) |

---

## 2. Twilio Voice AI Hackathon (Devpost) Rules & Judging Criteria

> **Provenance Caveat**: Direct fetches of `https://twilio.devpost.com/` (`S-212`) and `https://twilio.devpost.com/rules` (`S-213`) returned HTTP 403 (Cloudflare challenge). Facts below are derived from `search_web` summaries (`full_text_checked: false`) and **must be spot-checked manually in a browser before submission**.

| Dimension | Official Hackathon Details | Evidence IDs |
| :--- | :--- | :--- |
| **Submission Deadline** | **January 25, 2027, 5:00 PM PT** (January 26, 2027, 6:30 AM IST) | `EV-201` |
| **Judging & Winners** | Judging: Feb 4–16, 2027; Winners announced: Feb 19, 2027 (2:00 PM PT) | `EV-201` |
| **Tracks** | **Track 1**: *The Voice AI Agent* (practical tasks). **Track 2**: *The Voice-First NPC* (fictional persona/character over a live phone call). | `EV-202` |
| **Prize Pool ($30,000)** | Track 1: 1st `$7,500`, 2nd `$3,000`. Track 2: 1st `$7,500`, 2nd `$3,000`. Honorable Mentions: 6 × `$1,500`. | `EV-202` |
| **Judging Criteria (Stage Two)** | After Stage One pass/fail viability check, **5 equally weighted criteria** (20% each): (1) Technological Implementation, (2) Design, (3) Potential Impact, (4) Innovation and Idea, (5) Presentation. | `EV-204` |
| **Promo Credits** | `$25` Twilio promo code via Devpost hackathon resources tab (check claim cutoff in portal). | `EV-205` |
| **Allowed Twilio Voice Stack** | ConversationRelay (recommended), Agent Connect (recommended), Media Streams, or Elastic SIP Trunking + BYO LLM. | `EV-205` |
| **Required Deliverables** | (1) Live callable phone number for judges **OR** hosted outbound-call trigger (+ credentials if login-gated); (2) Public repo (GitHub/GitLab/Bitbucket) with top-level open-source license; (3) Text project description; (4) Public YouTube demo video **< 3 minutes** (judges not required to watch past 3:00; recommended to show live call in first 10–15s). | `EV-203` |
| **Eligibility / Exclusions** | Global (legal age of majority); excludes OFAC/sanctioned jurisdictions (Cuba, Iran, North Korea, Russia, Syria, Crimea, DPR, LPR, etc.). | `EV-204` |
| **Verification Gap** | Exact prohibited-content prose, AI-disclosure clauses, and promo-code expiry terms from `/rules` were not retrieved due to HTTP 403. Manual browser verification required at Gate 3/pre-submit. | `S-213` |

---

## 3. Twilio Voice Stack Technical Comparison (December 2026 Docs)

| Capability | **ConversationRelay (Direct)** | **Twilio Agent Connect (TAC)** (`twilio-agent-connect-python`) | **Media Streams** (`<Connect><Stream>`) | **Elastic SIP Trunking** |
| :--- | :--- | :--- | :--- | :--- |
| **Role** | Managed STT/TTS/turn-taking over JSON WebSocket (`wss://`) | Open-source MIT Python middleware bridging LLM agents to Twilio Voice, SMS, RCS, WhatsApp, Chat, Memory & Orchestrator | Raw bidirectional PSTN audio WebSocket (`audio/x-mulaw`, 8 kHz, base64 JSON) | Carrier SIP pipe (origination/termination) to external SIP servers (e.g., LiveKit, Pipecat) |
| **Maturity / Compliance** | Full docs updated Nov–Dec 2026; `turnDetection` **not** PCI/HIPAA (`EV-219`) | Active GitHub/docs updated Dec 2026; **not** PCI compliant (`EV-209`); telemetry on by default (`TAC_ANALYTICS_DISABLED=true`) (`EV-210`) | GA, regional support (US, IE1, AU1); mature | GA carrier trunking |
| **Python Integration** | FastAPI WebSocket server directly handling JSON events | `pip install "twilio-agent-connect[server]"` (**Python 3.11+** per README; docs quickstart says 3.10+ — minor drift) (`EV-207`, `EV-212`). Includes `TACFastAPIServer` auto-creating `/twiml`, `/ws`, `/webhook`. | FastAPI WebSocket processing base64 20ms G.711 μ-law frames | Requires SIP stack (e.g., LiveKit SIP / FreeSWITCH / Pipecat SIP transport) |
| **Voice Modes Supported** | Cascaded STT→LLM→TTS (Twilio-orchestrated Deepgram/Google STT + ElevenLabs/Google/Polly TTS) | Supports **ConversationRelay-Only Mode**, plus **OpenAI GPT-Live** (`[gpt-live]`) and **OpenAI Realtime** (`[openai-realtime]`) over Media Streams (`EV-206`, `EV-208`). Note: **No direct Gemini Live adapter** in core Python README; Google integration is separate repo (`twilio-agent-connect-google` for ADK/Agent Engine/Dialogflow CX) (`EV-211`). | Any custom STT/TTS or direct speech-to-speech (Gemini Live, OpenAI Realtime, Sarvam, Cartesia) | Any WebRTC/SIP media server (LiveKit Agents, Pipecat) |
| **Turn-Taking & Barge-In** | Built-in Twilio semantics-aware ML `turnDetection`, `ignoreBackchannel`, `echoPromptFiltering`, `interruptSensitivity` (`high`/`medium`/`low`), or Deepgram Flux native EOT (`EV-218`, `EV-219`) | Inherits ConversationRelay (in relay mode) or OpenAI Realtime / GPT-Live (in S2S mode) | **100% DIY** (VAD, barge-in detection, `clear` buffer + `mark` tracking) (`EV-229`) | Handled by external media server (LiveKit/Pipecat VAD) |
| **Noir / ARG Audio FX & Ambience** | Sequential **`play`** JSON command for MP3/WAV stingers/earcons (`source`, `loop`, `preemptible`, `interruptible`). **NO continuous background mixing or audio ducking** (`EV-215`) | Same as underlying channel (`ConversationRelay` or `Media Streams`) | **Full sample-level mixing**: continuous rain/tape-hiss bed, ducking, reverb, phone-filter DSP, rotary clicks | Full mixing inside LiveKit/Pipecat audio pipeline |
| **DTMF Keypad Puzzles** | Native `dtmfDetection="true"` → inbound `{"type":"dtmf","digit":"1"}` + outbound `sendDigits` (`EV-214`, `EV-218`) | Via underlying channel | Bidirectional `<Connect><Stream>` supports inbound/outbound `dtmf`; unidirectional `<Start><Stream>` does **not** (`EV-229`, `EV-230`) | RFC 2833/4733 DTMF via SIP |
| **Reconnection / Resilience** | `applicationReconnect="true"` buffers up to 500 inbound events / 10s; up to 5 reconnects (`EV-216`); `<Failover>` provider backup (`EV-222`) | Stateless horizontal scaling (`N` replicas behind LB; set `TWILIO_INSTANCE_PUBLIC_DOMAIN` per replica) (`EV-208`) | App must handle reconnects/buffers via `<Connect>` `action` URL | SIP session timers & HA trunk failover |
| **Base Twilio Cost (US Inbound Local)** | `$0.0085` + **`$0.0700`** = **`$0.0785/min`** `[VENDOR-REPORTED]` | Free OSS SDK; bills underlying channel + optional Memory/Orchestrator (`EV-233`) | `$0.0085` + **`$0.0044`** = **`$0.0129/min`** `[VENDOR-REPORTED]` | **`$0.0045/min`** origination (no Media Stream fee) `[VENDOR-REPORTED]` |
| **Hackathon Verdict** | **Best fastest-to-production default** for crisp voice turn-taking + Hindi/English switching + ElevenLabs v4 audio tags, **if** sequential stingers + vocal acting suffice | **Optional thin wrapper** only if using Twilio Memory/Orchestrator or multi-channel SMS; adds extra managed-service billing & learning curve (`EV-233`) | **Best choice if** continuous Noir ambient rain/soundscape mixing **OR** sub-`$0.02/min` telephony + native S2S (Gemini Live / Sarvam) is required | **Avoid for hackathon solo build** unless already running LiveKit/Pipecat infra; SIP/NAT/TLS ops overhead outweighs `$0.0084/min` savings |

---

## 4. ConversationRelay Protocol & Key Production Mechanics (`S-202`, `S-203`, `S-218`–`S-221`)

### 4.1 Inbound Messages (Twilio → FastAPI WebSocket)
1. **`setup`**: Sent immediately post-handshake (`X-Twilio-Signature` header **must** be validated). Includes `sessionId`, `callSid`, `from`, `to`, `callType`, `direction`, `customParameters` (`<Parameter>` tags), and when `applicationReconnect="true"`, `connectionType` (`initial` | `reconnect`) and `reconnectAttempt` (`EV-213`, `EV-216`).
2. **`prompt`**: Caller transcript (`voicePrompt`, `lang`, `last`). When `includeInPrompt="turn-state"` and `partialPrompts="true"`, includes `turnState` (`start` | `interim` | `end`). With `transcriptionLanguage="multi"`, `lang` is dynamically populated per utterance (`EV-213`).
3. **`dtmf`**: `{"type": "dtmf", "digit": "1"}` when `dtmfDetection="true"`.
4. **`interrupt`**: `{"type": "interrupt", "utteranceUntilInterrupt": "...", "durationUntilInterruptMs": 460}` — enables exact conversation-history truncation to what the caller actually heard!
5. **`info`**: `configUpdated` events when subscribed via `events="config-updated"`.
6. **`error`**: Session/validation errors (`64101`–`64114`). Sending **10 consecutive invalid messages** closes the WebSocket with code `1007` and error `64105` (`EV-217`).

### 4.2 Outbound Messages (FastAPI WebSocket → Twilio)
- **`text`**: Streamed LLM tokens (`token`, `last`, optional `lang`, `interruptible`, `preemptible`). Tagging the **first token** of a reply with `lang` speaks that single reply in another configured language without changing session state (`EV-220`).
- **`play`**: `{"type": "play", "source": "https://.../sfx.mp3", "loop": 1, "preemptible": false, "interruptible": true}`. Setting `loop: 0` repeats 1,000 times. **CRITICAL NOIR FINDING**: `play` is a turn-based sequential media command (like an earcon, rotary click, or voicemail beep) — ConversationRelay has **no native multi-track audio mixer or ducking** for simultaneous ambient rain underneath TTS (`EV-215`).
- **`sendDigits`**: Emits DTMF tones (`0-9`, `w`, `#`, `*`).
- **`language`** (shorthand) & **`config`** (full atomic update): Dynamically update `ttsLanguage`, `transcriptionLanguage`, `hints`, `voice`, `speechModel`, `turnDetection`, `interruptSensitivity`, etc. mid-call without dropping audio. Invalid fields reject the **entire** `config` atomically while keeping the call alive (`EV-220`). Note: switching `transcriptionLanguage` mid-utterance discards in-progress caller speech (`S-218`).
- **`hints`**: Dynamic comma-separated STT keyword biasing (`type: "hints"`) — ideal for Mystery/ARG proper nouns, suspect names, and Hindi/Hinglish clues!
- **`end`**: Gracefully ends session with optional JSON `handoffData` passed to `<Connect action="...">` (e.g., for transferring to a `<Play>` ending scene or TwiML hangup).

### 4.3 Critical Production Attributes & Error Codes
- **Turn Detection (`S-219`)**: `turnDetection="true"` runs Twilio's real-time audio ML model (`turnMinSilence` 100–2000ms, default `300` ms; `eotThreshold` 0.5–0.9, default `0.8`; `speechTimeout` 600–5000ms, default `2000` ms, must be ≥ `turnMinSilence + 300` ms). Bypassed when `speechModel="flux"` (Deepgram Flux supplies its own EOT model).
- **Resilience (`S-220`, `S-221`)**: `applicationReconnect="true"` survives container restarts/deploys (codes `1001`, `1006`, `1011`, `1012`, `1013` or 45s ping timeout; 3 attempts at 500ms/1s backoff; max 5 reconnects per call; buffers 500 events / 10s). Key session state in Redis/DB by `sessionId`. Note: `speechTimeout` does **not** fire on initial total caller silence — implement an app-side silence timer (`S-220`).
- **Key Error Codes**: `64101` (invalid TwiML), `64102` (WS connect failed), `64104` (max call duration), `64105` (WS ended), `64106` (unsupported lang/voice combo), `64107` (invalid WS msg), `64108` (RTP timeout), `64109` (concurrency limit reached — crucial for multi-judge stress tests!), `64111`/`64112` (TTS error), `64114` (ASR connection error).
- **Echo Protection**: `echoPromptFiltering="true"` prevents TTS bleed from triggering self-interruption; Twilio recommends ElevenLabs for word-level timing accuracy (`EV-223`).

---

## 5. Hindi (`hi-IN`), English (`en-IN` / `en-US`) & Hinglish Support Matrix

From official Twilio `voice-configuration` (`S-217`, updated Oct 30, 2026), `<ConversationRelay>` (`S-203`), and Deepgram `multilingual-code-switching` (`S-225`):

| Language Code | Default TTS Provider | Default Voice ID | Default STT Provider | Default Speech Model | Notes for Noir / Hinglish |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`multi`** (auto-detect) | **ElevenLabs** (mandatory!) | `ygiXC2Oa1BiHksD3WkJZ` | **Deepgram** (mandatory!) | `nova-3-general` | Auto-detects spoken language per utterance & attaches `lang` to `prompt`; ElevenLabs infers reply language from text tokens (`EV-221`, `EV-224`). With `speechModel="flux"`, `<Language>` elements act as `language_hint` biases! |
| **`hi-IN`** (Hindi) | **ElevenLabs** | `IvLWq57RKibBrqZGpQrC` | **Deepgram** | `nova-3-general` | Native default Hindi voice + Deepgram Nova-3 (`EV-224`). Google/Amazon Polly also selectable via `<Language>` (SSML supported on Google/Polly, not ElevenLabs v3/v4). |
| **`en-IN`** (Indian English) | **ElevenLabs** | `mCQMfsqGDT6IDkEKR20a` | **Deepgram** | `nova-3-general` | Huge originality unlock for culturally grounded South Asian Noir/ARG voice (`EV-224`). |
| **`en-US`** (US English) | **ElevenLabs** | `UgBBYS2sOqTuMpoF3BR0` | **Deepgram** | `nova-3-general` | Default model without suffix is **Flash 2** for `en-US` and **Flash 2.5** for all other languages (`EV-226`). |

### Game-Changing Expressivity Feature: ElevenLabs v4 Audio Tags (`S-217`)
- Append **`-v4`** or **`-v4_turbo`** (e.g., `IvLWq57RKibBrqZGpQrC-v4-0.35_0.8`, omitting `speed` or keeping it `1.0`) to unlock **ElevenLabs v4** (`[VENDOR-REPORTED]`: ~100ms median inference latency, 90+ languages with native accents) (`EV-225`).
- Inline natural-language **audio tags** inside `text` tokens replace SSML `<break>` tags:
  - `[whispering]`, `[sarcastic]`, `[sighs]`, `[laughs]`, `[clears throat]`, `[gasp]`, `[slow, low voice]`, `[unhurriedly]`
  - Directly addresses the lack of continuous background ambience in ConversationRelay by delivering theatrical Noir acting!
- **Caveats**: Lower `stability` (`0.35`) allows more expressive acting; repeat tempo tags on each sentence; never append `[neutral]` at the end (may be read aloud); Devanagari/English code-switched text normalization should be tested with `elevenlabsTextNormalization="on"` vs `"off"` (latency vs pronunciation).

### Deepgram Nova-3 Multilingual Code-Switching (`S-225`)
- `language=multi` on Nova-3 supports **55 languages** with real-time streaming & per-word language tags; recommended `endpointing=100` ms for code-switching (`EV-227`).
- Optional `language_hint` biases detection toward expected languages (e.g., `en` + `hi`) without excluding others; `flux-general-multi` supports native code-switching with `TurnInfo.languages`.
- *Gap to verify in Track C/D*: Real-world WER on noisy 8 kHz PSTN Hinglish (Devanagari vs Latin transliteration output) — vendor docs don't publish Hinglish telephony WER.

---

## 6. Official Twilio Pricing Table (December 2026) — `[VENDOR-REPORTED]`

| Component | Region / Tier | Official Rate | Source |
| :--- | :--- | :--- | :--- |
| **Local Phone Number** | US | **`$1.15 / mo`** | `S-207` (`EV-231`) |
| **Toll-Free Phone Number** | US | **`$2.15 / mo`** | `S-207` (`EV-231`) |
| **Toll-Free Phone Number** | India | **`$20.00 / mo`** (no local inbound listed) | `S-210` (`EV-235`) |
| **Programmable Voice — Inbound** | US Local / Toll-Free | **`$0.0085 / min`** / `$0.0220 / min` | `S-207` (`EV-231`) |
| **Programmable Voice — Inbound** | India Toll-Free | **`$0.3041 / min`** (prohibitive for hackathon!) | `S-210` (`EV-235`) |
| **Programmable Voice — Outbound** | US Local & Toll-Free | **`$0.0140 / min`** | `S-207` (`EV-231`) |
| **Programmable Voice — Outbound** | India Landline / Mobile | **`$0.0699 / min`** / **`$0.0496 / min`** | `S-210` (`EV-235`) |
| **Call Recording** | US (storage separate) | `$0.0025 / min` (audio redaction `$0.0100/min`) | `S-207` (`EV-231`) |
| **Media Streams Add-on** | US & India | **`$0.0044 / min`** (on top of Voice) | `S-207`, `S-210` (`EV-232`) |
| **ConversationRelay Add-on** | US & India | **`$0.0700 / min`** (on top of Voice) | `S-207`, `S-222` (`EV-232`) |
| **Elastic SIP Origination / Term.** | US Local / Toll-Free | Orig: **`$0.0045/min`** (`$0.0180` TF); Term: from `$0.0011/min` | `S-209` (`EV-234`) |
| **Conversation Orchestrator** | Global | `$0.0002 / 1K chars` ingested (redaction `$0.0120/1K`) | `S-222` (`EV-233`) |
| **Conversation Memory** | Global | Profiles: `$0.005 / daily utilized profile` (`100K` ops/mo free, then `$0.08/1K`); Memory gen: `$0.0028/1K chars`; Recall: `$0.007 / recall` | `S-222` (`EV-233`) |
| **Conversation Intelligence** | Global | `$0.005 / 1K chars` (Twilio operators); Custom: `$0.002` in / `$0.018` out | `S-222` (`EV-233`) |
| **SMS** | US (Local/TF) | `$0.0083 / segment` in & out + carrier fees (`$0.0045–$0.0062` out) | `S-208` (`EV-236`) |
| **SMS** | India (Outbound) | `$0.0832 / segment` (Intl/Alpha Sender ID) + `$0.001` failed fee | `S-211` (`EV-236`) |

### Budget Reality Check Against `$25` Twilio Promo Credit
- **Option A — ConversationRelay (US Local Number)**: `$1.15/mo` number leaves `$23.85` → **`~303 inbound minutes`** at `$0.0785/min` (~101 three-minute calls!). Note: official pricing pages (`S-222`, `S-207`) state voice costs are billed separately, and **do NOT explicitly print a pass-through line item for Deepgram/ElevenLabs** — verify in Twilio Console test billing on Day 1 whether `$0.07/min` bundles ElevenLabs v4 + Deepgram Nova-3 at zero extra cost (huge gap/conflict across third-party blogs vs official pricing wording).
- **Option B — Media Streams (US Local Number)**: `$1.15/mo` leaves `$23.85` → **`~1,848 inbound minutes`** at `$0.0129/min` on Twilio alone (external STT/TTS/S2S billed out of `<$20/mo` AI API budget).
- **India Number Warning**: Never buy an India toll-free number (`$20/mo + $0.3041/min`) — it instantly wipes out the `$25` credit! Use a **US Local Number** (`$1.15/mo`) for inbound PSTN judging; note outbound test calls to India mobiles cost `$0.0496/min`.

---

## 7. Data Privacy & AI Nutrition Facts (`S-201`)

Twilio's AI Nutrition Facts JSON embedded in `S-201` explicitly confirms for ConversationRelay default base models across **Deepgram (Nova2 label)**, **Google AI**, **Amazon AI (Polly)**, and **ElevenLabs (Flash 2 / Flash 2.5 label)**: `baseModelCustomerData: false` and `vendorModelCustomerData: false` (default base models are **not** trained on customer data), though TwiML `<Say>` logs are retained up to 30 days for debugging (`EV-228`). Note minor label lag: `S-201` Nutrition Facts still cite `Deepgram Nova2` and `ElevenLabs Flash 2/2.5` while `S-217` defaults to `nova-3-general` and offers `v4`.

---

## 8. Key Gaps & Handoff Flags for Synthesis / Track C & D
1. **Devpost `/rules` fine print (`S-213`)**: Cloudflare HTTP 403 blocked verbatim inspection of prohibited content, IP/copyright, AI disclosure, and promo-credit expiry terms. Flag as manual pre-submission verification.
2. **ConversationRelay `$0.07/min` billing inclusion**: Official Twilio pricing page (`S-222`) says voice costs are separate, without explicitly printing "ElevenLabs v4 & Deepgram Nova-3 included with no surcharge" — verify via a 2-minute live test call inside Twilio Console Billing Usage before scaling.
3. **India caller usability**: Calling a US `+1` number from India via PSTN incurs international dialing charges for Indian judges/testers — consider offering a free optional browser/WebRTC dialer or outbound-call trigger alongside the live `+1` number if allowed by Devpost rules.
4. **Noir Soundscapes Trade-off**: ConversationRelay `play` is sequential only (great for rotary dial clicks, tape-start beep, switchboard buzz, voicemail stingers), **not** continuous ambient rain under speech. Decide in Stage 3 ADR whether ElevenLabs v4 audio tags + sequential `play` stingers beat Media Streams' custom 8 kHz μ-law mixer + DIY barge-in complexity.
