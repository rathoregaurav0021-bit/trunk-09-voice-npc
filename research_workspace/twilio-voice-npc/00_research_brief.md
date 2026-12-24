# Research Brief: Production-Standard Voice-First NPC (Twilio Voice AI Hackathon)

- **Problem Slug**: `twilio-voice-npc`
- **Date**: 2026-12-23
- **Execution Tier**: Tier 2 (Standard Problem-to-Solution — Research & Build Plan Only)
- **Hard Budget Cap**: Max 4 parallel worker tracks | 50 searches | 3 rounds (warn at 80% = 40 searches)
- **Gate 1 Status**: APPROVED (user confirmed constraints on 2026-12-23)

## 1. Problem Statement (No Solution Hints)
In the Twilio Voice AI Hackathon (Track 2: *The Voice-First NPC*, deadline 2027-01-25), callers hate robotic menus, awkward turn-taking silences, and brittle "demo-grade" voice bots that break character, hallucinate, forget prior calls, or collapse under interruptions, PSTN noise, and bilingual code-switching. The goal is to research, architect, and produce a production-standard blueprint for an original, memorable live phone persona ("a voice agent people want to call back") pairing Twilio's voice infrastructure with a bring-your-own LLM backend — delivering a working public phone number judges can call directly, backed by verifiable latency, reliability, safety, bilingual fluency (Hindi & English), and replayability engineering.

## 2. Hard Constraints & Locked Decisions (Approved at Gate 1)
- **Target Deliverable Scope**: Research dossier + architecture decisions + EARS PRD + Technical Design RFC + Implementation Plan/RTM (**research & build plan only; no application code written in this phase**).
- **Persona Genre**: **Mystery / Noir / Interactive ARG hotline** (high replayability, episodic clues, compelling reason to call back).
- **Backend Language / Runtime**: **Python (FastAPI)** — aligned with Twilio Agent Connect (TAC) Python SDK and AI ecosystem.
- **Languages**: **Hindi and English only** (including natural Hinglish code-switching mid-turn and mid-call).
- **Budget / Cost Ceiling**: **Hackathon-lean** — `$25` Twilio promo credit + `<$20/month` cloud hosting and LLM/voice APIs during build + judge testing period. Requires an explicit per-minute call cost model (`$/call-minute`).
- **Scale / Latency / Performance**: Sub-1.0s perceived median turn-response latency target (evaluate real-world feasibility for Hindi/English cascaded vs speech-to-speech), clean barge-in handling, concurrent multi-judge call stability (10–50 concurrent live calls without cross-caller state leakage).
- **Security / Compliance / Licensing**: Public open-source repo requirement; Twilio webhook signature validation (`X-Twilio-Signature`); prompt-injection / jailbreak resistance (persona integrity); AI caller disclosure & recording consent (US FCC / state two-party consent + India DPDP Act 2023/rules context); no leaked API keys; toll-fraud/abuse & spend caps for a publicly posted phone number.
- **Hackathon Submission Deadlines & Rules**: Devpost Twilio Voice AI Hackathon (Track 2: Voice-First NPC), deadline 2027-01-25; requires public OSS repo, `<3-minute` demo video, text description, and live callable phone number for judges.
- **Explicit Assumptions**:
  1. Single flagship original character/concept selected via weighted scoring matrix (no copyrighted IP).
  2. Cloud deployment with persistent TLS + WebSocket support (Fly.io, Railway, Cloud Run, or Render) rather than local `ngrok` for judge reliability.
  3. Inbound PSTN calling is primary; optional outbound SMS clue/artifact follow-up only if cost, A2P 10DLC / India DLT compliance, and budget allow.

## 3. Scope & Explicit Non-Goals
- **In Scope**:
  - Comparative evaluation of Twilio Voice stacks (`Agent Connect (TAC)` vs `ConversationRelay` direct vs `Media Streams` vs `Elastic SIP Trunking`).
  - Bilingual (English + Hindi + Hinglish) voice pipeline & model comparison: STT, TTS, expressive character voices, code-switching accuracy, turn-taking/barge-in, cascaded (STT→LLM→TTS) vs native speech-to-speech (Gemini Live / OpenAI Realtime).
  - Stateful Mystery/Noir/ARG NPC architecture: deterministic mystery state machine + LLM narrative improvisation, long-term caller memory, lore grounding (anti-hallucination), cross-call progression, optional non-speech immersion cues (soundscapes/earcons/DTMF), graceful in-character fallback.
  - Production telephony hardening: public-number abuse protection, rate/duration/spend caps, observability/tracing, automated voice evals, webhook validation, disclosure/compliance.
  - 3–4 original Noir/Mystery/ARG concept candidates scored for voice-only uniqueness, bilingual charm, replayability, and hackathon judging appeal.
  - Full Tier 2 specification suite (`01`–`05` + `07_executive_summary.md`).
- **Non-Goals (Explicitly Out of Scope)**:
  - Writing or deploying production application code during this research phase.
  - Supporting languages other than English and Hindi (including Hinglish).
  - Building custom telephony hardware or fine-tuning base acoustic/LLM foundation models from scratch.
  - Using copyrighted/trademarked fictional characters.
  - Enterprise contact-center multi-tenant billing or full Twilio Flex agent desktop workflows.

## 4. Target Success Criteria (Hackathon Judging + Production Standards)
- **Latency & Conversational Naturalness**: Median voice-to-voice turn latency benchmarked realistically against English & Hindi/Hinglish stacks (`<= 1.0s` target or honest documented floor with filler/diegetic bridge cues) and clean interruption/barge-in recovery.
- **Bilingual Fluency**: Reliable recognition and natural expressive synthesis across English, Hindi, and Hinglish code-switching without breaking character or garbling Devanagari/Latin mixed text.
- **Persona Integrity & Replayability**: Deterministic progression state machine preventing spoilers/hallucinations, zero unguarded character-breaks under adversarial caller prompts, persistent caller-scoped memory + opt-out/reset so callers want to dial back.
- **Unit Economics & Production Hardening**: Validated `$/call-minute` model staying safely inside `$25 Twilio + <$20/mo cloud/AI` budget; signature verification, spend/duration caps, abuse throttling, prompt-injection isolation, AI disclosure, observability, and <3-min judge demo verification plan.

## 5. Multi-Perspective Question Map (STORM Pre-Writing)

| Persona Lens | Primary Goal | Known Blind Spot | Core Retrievable Questions (4–6 each) | Priority Source Channels |
| :--- | :--- | :--- | :--- | :--- |
| Domain Specialist (Voice AI, Multilingual ASR/TTS & NPC Theory) | Natural turn-taking, latency budgets, Hindi/Hinglish code-switching ASR/TTS, believable NPC memory & state design | May ignore telephony packet loss, codec limits, & hackathon budget | Q1. What latency thresholds govern perceived naturalness in live voice turn-taking & barge-in? Q2. How do research papers architect believable LLM NPCs (memory streams, neuro-symbolic state machines, anti-spoiler/persona consistency)? Q3. Cascaded (STT→LLM→TTS) vs native speech-to-speech (Gemini Live / OpenAI Realtime): what do independent studies/benchmarks say on latency, cost, tool-calling reliability, and Hindi/English code-switching? Q4. How do 8 kHz μ-law PSTN codecs degrade STT, emotion, and TTS quality (especially Hindi/Hinglish)? Q5. What eval frameworks measure voice NPC quality (turn-taking error, WER on code-switching, persona fidelity, hallucination)? | OpenAlex, arXiv, Semantic Scholar |
| Production Practitioner (Twilio, Python FastAPI & Cloud Telephony Eng) | Reliable live phone architecture, native Hindi/English support in Twilio, low ops toil, exact TCO | May anchor to default starter templates or gloss over preview SDK quirks | Q1. What exact APIs, WebSocket events, Python SDK maturity, and limits differentiate Twilio Agent Connect (TAC), ConversationRelay, Media Streams, and Elastic SIP Trunking in 2026? Q2. Which STT/TTS providers, voices, Hindi (`hi-IN`) & English (`en-US`/`en-IN`) language configs, dynamic language switching, SSML/prosody, audio effects, and DTMF work natively inside ConversationRelay? Q3. How do Fly.io / Railway / Cloud Run / Render handle long-lived Twilio WebSockets (idle timeouts, TLS, cold starts, free/cheap tier)? Q4. What is the exact per-minute TCO stack (Twilio PSTN + ConversationRelay + STT/TTS + LLM + DB + hosting) for English & Hindi/Hinglish? Q5. What known bugs, latency spikes, or limitations exist in `twilio-agent-connect-python` and ConversationRelay GitHub repos/issues? | Twilio official docs, GitHub (`twilio/*`), pricing pages, Cloud docs |
| Skeptical Auditor (Security, Safety, Compliance & Bias) | Catch public-phone abuse, jailbreaks, vendor hype, privacy/legal traps (US + India) | May over-index on worst-case threats vs creative magic | Q1. What exact abuse vectors threaten a publicly posted hackathon phone number (toll fraud, robocall spam, long-duration drain, prompt-injection, caller-ID spoofing)? Q2. How do AI-disclosure, call-recording, and automated-call laws (US FCC AI robocall rules, one/two-party consent, India TRAI TCCCPR / DPDP Act 2023 & Rules) affect a live demo hotline? Q3. Where do vendor latency/accuracy claims (Twilio, OpenAI, Google, ElevenLabs, Deepgram, Cartesia, Sarvam AI) diverge from independent benchmarks? Q4. How do streaming guardrails stop prompt-injection/character-breaks/unsafe speech without wrecking turn latency? Q5. What preview/beta stability, lock-in, or A2P 10DLC / India DLT SMS restrictions exist? | Independent benchmarks, FCC/TRAI/DPDP advisories, OWASP LLM/voice security, HN, GitHub issues |
| Adjacent-Field Expert (Interactive Theater, ARG, Noir Audio Fiction, Game Design) | Make callers *want to call back* — hook, pacing, diegetic UX, mystery/progression | May ignore LLM drift or unit economics | Q1. What mechanics made iconic phone-based ARGs/hotlines/audio games memorable and viral (e.g., first-10-seconds hook, dead-drops, callback loops, cliffhangers)? Q2. How do audio mysteries structure clues, branching arcs, and repeat-call rewards inside 2–4 minute calls? Q3. How can non-speech audio cues (rain/noir ambience, rotary clicks, tape hiss, DTMF keypad puzzles, whispered clues) work within ConversationRelay vs Media Streams? Q4. What diegetic failure-recovery patterns preserve immersion when LLM/API latency spikes ("static on the line", "switchboard switching")? Q5. How does bilingual English/Hindi (Hinglish) Noir/Mystery unlock unique cultural originality over generic US detective clichés? | Postmortems, ARG/game-design talks, voice UX case studies |
| End-User / Judge / Decision Owner | Winning hackathon execution, instant "wow" factor, verifiable prod readiness | May underestimate build complexity in ~33 days | Q1. What are the exact Twilio Voice AI Hackathon rules, judging criteria, prizes, tracks, promo credits, and prohibited content policies on Devpost? Q2. What differentiated past Voice AI / Twilio hackathon winners from generic "chatbot on a phone" entries? Q3. What architecture/scope fits cleanly in a ~30-day solo build window while genuinely meeting production standards? Q4. How do judges actually experience a Track 2 submission (3-min video + live cold call on an unknown number — cold-start, first-time caller vs returning caller demo)? Q5. What observability/telemetry artifact or live companion view proves production rigor without violating "voice-first" focus? | Devpost hackathon page, Twilio rules/blog, past winner writeups |

## 6. Stopping Criteria
Retrieval stops when at least **two** substantive criteria hold (or the Hard Budget Cap triggers):
1. Coverage: Every question cluster above and every option-matrix cell has primary-source backing.
2. Saturation: The last 5 consecutive inspected sources add zero new mechanisms, trade-offs, or failure modes.
3. Diversity: Every load-bearing recommendation has >= 2 independent, non-derivative sources.

## 7. Execution Mode Declaration
- **Subagent/delegation tool available on this host?**: YES (checked: `invoke_subagent` tool available in this session)
- **Stage 2 tracks**: `delegated workers` (4 parallel `invoke_subagent` workers using `self`: Track A Formal Academic/Voice & NPC Theory, Track B Official Twilio/Hackathon/Provider Docs, Track C Practitioner Engineering/OSS/Hindi-English Stacks/Cloud/Costs, Track D Counter-Evidence/Security/Compliance/ARG & Replayability)
- **Stage 5 verification**: `isolated subagent` (fresh `invoke_subagent` Verifier reading only disk artifacts in `research_workspace/twilio-voice-npc/`)
- **Inline / reduced-assurance approval**: NOT NEEDED (full delegated & isolated execution modes available)
