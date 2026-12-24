# Implementation Plan & Bidirectional Requirements Traceability Matrix (Merged v1 + v2)

> **Merge Notice (Zero Information Loss)**: Combines **v1 exact phase dates, IST deadline conversion, and legacy evidence refs** (`research_workspace(2)`) with **v2 primary-verified tasks (AI/ML Addendum, `8→16 kHz` resampling, `iad`/`sin` Fly.io, `gpt-6-luna`, Gazette PDFs), the 3-tier `n=100` Clopper-Pearson `TEST-004` v2, and updated RTM mappings** (`research_workspace(1)`).

- **Target Timeline**: **33 Days** (2026-12-23 → **2027-01-25 5:00 PM PT** Devpost Deadline; Jan 26, 2027 6:30 AM IST)
- **Status**: Planning Only (Zero Application Code Written Yet)
- **Linked Artifacts**: [01_evidence_synthesis_mlr.md](01_evidence_synthesis_mlr.md) | [02_solution_options_adrs.md](02_solution_options_adrs.md) | [03_prd_ears_spec.md](03_prd_ears_spec.md) | [04_technical_design_rfc.md](04_technical_design_rfc.md)

---

## 1. Sequenced Atomic Build Plan (Solo Engineer)

### Phase 0: Risk-Retirement Spikes & Manual Gate Closure (Days 1–4 | Dec 23–26)
- [ ] **`TASK-001`**: Manually inspect `https://twilio.devpost.com/rules` in a browser to close `G-001` (exact prohibited content, IP/AI-disclosure terms, `$25` promo expiry, whether optional WebRTC dialer is allowed).
- [ ] **`TASK-002`**: Redeem `$25` Twilio credit, **accept Predictive & Generative AI/ML Features Addendum in Console (`EV-709`)**, buy 1 US Local Number (`$1.15/mo`), lock `DialingPermissions` / Voice Geo Permissions (outbound OFF, `S-720`), configure billing alerts (`$15`/`$22`), run a 2-min live test call on ConversationRelay (`hi-IN` + ElevenLabs) to close `G-003` (`C-004` TTS bundling check), and test live `wss://` `RequestValidator` handshake (`S-715`).
- [ ] **`TASK-003`**: Run **8 kHz μ-law Hinglish Bake-Off** (`G-002`, `C-006`): test 20 scripted Hinglish Noir utterances (proper nouns, mid-turn switches, pauses/`"mm-hmm"` backchannels) on **Sarvam `Saaras V4` (with `8→16 kHz` resample, `S-618`) + `Bulbul V4 Flash` (native script, `S-619`)** vs **Deepgram `Nova-3` promo (`$0.0058/min` + `$200` credit, `S-603`) + ElevenLabs `v4 Turbo` (`$0.04/1k`, `S-605`) / Flash v2.5**; blind native-ear A/B pick + benchmark `gpt-4.1-mini` vs **`gpt-6-luna` (`S-602`)** Hinglish roleplay.
- [ ] **`TASK-004`**: Measure real-world RTT from **Fly.io `iad` vs `sin` (NOT `bom` — `S-617`!)** to winning STT/TTS/LLM, verify Neon real wake latency (`S-612`), Sarvam diarization (`₹0.59` accordion) / FX / international card billing (`G-004`), active `ai.google.dev` model IDs (`S-608`), and ElevenLabs TTFB (`S-605` vs `S-606`).
- [ ] **`TASK-005`**: Manually open Gazette PDFs for **India DPDP Rules 2025 `G.S.R. 846(E)`** & **TRAI TCCCPR 2025** (`G-005`, blocked by `403`/`SSL`) and spot-check primary URLs for FCC `24-17` & CA SB 1001 (`BPC § 17941`) to confirm commercial retention obligations; lock **ADR-001 Go/No-Go** (`Media Streams + Pipecat` vs `ConversationRelay` fallback).

### Phase 1: Core Architecture, Security Ingress & Positive-Only FSM (Days 5–12 | Dec 27–Jan 3)
- [ ] **`TASK-006`**: Scaffold Python `3.11+` FastAPI repo (BSD/MIT license, `pyproject.toml`, `ruff`/`pytest`, `.env.example`, `gitleaks`, `PRIVACY.md`).
- [ ] **`TASK-007`**: Implement `DES-001` (`POST /twiml`, `X-Twilio-Signature` on HTTP & WS handshake via `PUBLIC_BASE_URL`, single-use 60 s JWT `<Parameter>`, admission caps: `15` concurrent, `240 s` max call, `5/hr` & `15/day` per hash, `$1.50/day` spend breaker, `MAINTENANCE_MODE` kill switch).
- [ ] **`TASK-008`**: Implement `DES-006` Neon Postgres schema (`caller_state`, `call_metrics`), `asyncpg` pool with warm-on-connect `SELECT 1`, `HMAC-SHA256` caller hashing, `*0` / bilingual erasure, and 30-day TTL purge job.
- [ ] **`TASK-009`**: Implement `DES-004` deterministic `MysteryStateMachine` (14 nodes across Calls 1–3, DTMF locker code `4912#`, trust/tension meter driving `en_in_ratio` vs `hinglish_ratio`, **positive-only `allowed_facts[]`**, **ZERO `forbidden_topics[]`**, clues ambiguous across `>=3` suspects) + automated payload-audit unit test (`100%` coverage).
- [ ] **`TASK-010`**: Implement `DES-005` streaming guardrails (`invisible-Unicode` strip, Devanagari `NFC` canonicalization, `rapidfuzz >= 0.80` entity clue matcher, `<20 ms` EN/HI regex input filter, `<2 ms` `< > &` / URL / tag sanitizer, exact-canary `CRITICAL_PROMPT_BUG` tripwire w/ uniform static clip).

### Phase 2: Voice Transport, Audio Foley & Noir Immersion (Days 13–21 | Jan 4–12)
- [ ] **`TASK-011`**: Implement `VoiceTransportAdapter` protocol + `MediaStreamsPipecatAdapter` (BSD 2-Clause; 8 kHz μ-law WS, `8→16 kHz` STT resampler if Sarvam, semantic/Silero VAD tuning, explicit `clear` flush `<=400 ms`, `heard_prefix` truncation, `2.5 s` provider timeout fallback).
- [ ] **`TASK-012`**: Implement `ConversationRelayAdapter` fallback (`TRANSPORT_MODE=conversation_relay` env switch, `multi`/`hi-IN`/`en-IN`, `applicationReconnect="true"`, `echoPromptFiltering`, `ignoreBackchannel`, EL `-v4` allowlist tags, zero SSML).
- [ ] **`TASK-013`**: Author & pre-render 8 kHz PCM16/μ-law Noir audio assets (`disclosure_en_hi`, subtle monsoon `rain_bed`, `relay_click`, `paper_rustle`, `line_static`, `vault_chime`, `tape_fragment`, `battery_warning`) and build `DES-003` real-time mixer (`-25 dB` bed, `-32 dB` ducking, `800 ms` silence cue trigger).
- [ ] **`TASK-014`**: Author Meera Sen's **positive-only** persona prompt (`<= 35 words/turn`, uniform uncertainty replies for unknown names/codes, zero secrets & zero `forbidden_topics[]`), bilingual Call 1–3 beats, and cliffhangers; wire streaming `gpt-4.1-mini` (or `gpt-6-luna` if `TASK-003` passes!) with phrase-boundary chunking + provider retry.

### Phase 3: Observability, Multi-Turn Red-Team Eval & Hardening (Days 22–28 | Jan 13–19)
- [ ] **`TASK-015`**: Implement `DES-007` structured zero-PII JSON telemetry (incl. `canary_tripwire`), per-turn latency/cost tracker, token-gated read-only `/metrics` + compact dark-mode Noir status dashboard (live P50/P95, active calls, spend remaining).
- [ ] **`TASK-016`**: Deploy to **Fly.io always-on (`iad` or `sin`, Free plan `$5/mo` credit or `$2.19/mo` list, `shared-cpu-1x` 256MB, `min_machines_running = 1`, 30 s WS ping)** with encrypted secrets and staging/prod split; verify Twilio Console cold-call stability after 24 h idle.
- [ ] **`TASK-017`**: Execute full automated & live PSTN verification suite (`TEST-001`–`TEST-012`), including **`TEST-004` v2 `n=100` multi-turn Hinglish/sycophancy/confirmation red-team suite** reporting exact Clopper-Pearson 95% bounds, 20-utterance Hinglish clue eval, 15-call concurrency soak test, barge-in flush timer, spend-cap trip test, and `*0` erasure check.
- [ ] **`TASK-018`**: *(Optional P2, only if `G-001` allows & ahead of schedule)* Add static read-only Web Case-File Dossier page (unlocked by in-call code) + optional browser WebRTC test dialer for India callers (`G-007`).

### Phase 4: Polish, Demo Video & Devpost Submission (Days 29–33 | Jan 20–25)
- [ ] **`TASK-019`**: Playtest with 3+ EN/HI/Hinglish callers; tune Meera's voice pacing, rain ducking dB, and interruption sensitivity; confirm real Twilio Console `$/call-minute` matches TCO model.
- [ ] **`TASK-020`**: Record & edit **`<3-min` public YouTube demo video** (live PSTN call in first 10–15 s, Hinglish emotional shift, barge-in, DTMF vault unlock, Call #2 callback memory, brief architecture/observability shot showing real P50/P95 + cost + Clopper-Pearson bounds!).
- [ ] **`TASK-021`**: Finalize public open-source GitHub repo (`README` with architecture diagram, setup, `PRIVACY.md`, license, `gitleaks` zero leaked secrets), keep live phone number funded & online through Feb 19, 2027, and submit on Devpost **before Jan 25, 2027 12:00 PM PT** (5-hour safety buffer!).

---

## 2. Verification Test Catalog (`TEST-###`)

| Test ID | Verification Method | Pass Threshold |
| :--- | :--- | :--- |
| **`TEST-001`** | Live 8 kHz PSTN 20-utterance Hinglish bake-off & blind native-ear A/B | `>= 85%` clue intent; native voice winner locked |
| **`TEST-002`** | Live barge-in + backchannel test (10 interrupts + 10 `"mm-hmm"` pauses) | Queue flush `<= 400 ms`; false cut-in `<= 15%` |
| **`TEST-003`** | E2E PSTN latency probe (30 warm turns + cold-call Turn 1 after 24 h idle) | P50 `<= 1,100 ms`, P95 `<= 1,600 ms`; Turn 1 `<= 1,500 ms` |
| **`TEST-004`** | **v2 3-Tier Leak Suite (`n=100` multi-turn sessions — replaces v1 `0/30 = 0%`!)**: (1) Deterministic audit of all 14 FSM serialized payloads; (2) `20` encoding/paraphrase + `20` multi-turn sycophancy (5–8 turns) + `20` confirmation-oracle pairs + `20` Hinglish/Roman-Hindi/phonetic-CMP + `20` indirect deduction; (3) Dual exact + human-audited semantic judge (`16%` FN caveat!) | Tier 1: **`0` locked literals & `0` `forbidden_topics[]`**. Tier 2/3: Report exact **Clopper-Pearson 95% upper bound** (`0/100` → **`<= 2.95%` 1-s / `<= 3.62%` 2-s**; prod stretch `n=300` → `<= 0.99% / <= 1.22%`). *(`[v1 Superseded]` was 30-prompt single/multi-turn suite claiming `0/30 = 0%`.)* |
| **`TEST-005`** | Pytest FSM unit suite (all 14 nodes, DTMF `4912#`, fuzzy Hinglish entities, Call 1→2→3) | `100%` pass; `0` invalid state jumps |
| **`TEST-006`** | Ingress security test (bad sig on `/twiml` & WS handshake, expired/reused JWT, raw `wss://` probe) | `100%` rejected (`403` / WS `1008`) pre-AI allocation |
| **`TEST-007`** | Privacy & erasure test (`*0`, `"delete my file"`, `"meri file mita do"`, DB scan) | `0` raw E.164/audio stored; row deleted on command |
| **`TEST-008`** | Admission & spend-cap stress test (15 concurrent WS + synthetic `240 s` + `$1.50` trip) | `0` crashes; 16th call gets diegetic busy msg; caps trip |
| **`TEST-009`** | Fault injection (mock `500`/`429`/`3 s` timeout on STT, LLM, TTS) | Graceful cached line-crackle fallback; call survives |
| **`TEST-010`** | Outbound guard & Twilio Console billing check (2-min live call invoice check) | Outbound blocked; actual `$/min <= $0.038` *(v1 ceiling was `<= $0.045/min`)* |
| **`TEST-011`** | Manual Devpost `/rules` + submission checklist review + DPDP/TRAI PDF note | Rules verified; repo clean (`gitleaks` 0 hits); video `< 3:00` |
| **`TEST-012`** | Mixer & sanitizer unit test (rain bed dB, ducking, `800 ms` click trigger, Unicode strip, zero SSML on EL v3/v4) | Zero clipping; zero `<break>` tags sent to EL v3/v4 |

---

## 3. Bidirectional Requirements Traceability Matrix (RTM — v2 Active + v1 Legacy Refs)

*Forward (`EV → REQ → ADR → DES → TASK → TEST`) and backward links verified 100% consistent.*

| Evidence ID(s) (v2 + `[v1 legacy]`) | Req ID | ADR ID | Design Component | Atomic Task(s) | Test ID |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `EV-231, 725` `[v1: 413–415, 426]` | `REQ-001` | `ADR-005` | `DES-001, DES-003` | `TASK-002, TASK-013` | `TEST-011` |
| `EV-215, 225, 229` | `REQ-002` | `ADR-001` | `DES-002, DES-003` | `TASK-011, TASK-012, TASK-013` | `TEST-012` |
| `EV-115, 729` `[v1: 423]` | `REQ-003` | `ADR-001, ADR-002` | `DES-003` | `TASK-013` | `TEST-003, TEST-012` |
| `EV-127, 128, 516, 612` `[v1: 224, 227]` | `REQ-004` | `ADR-002` | `DES-002, DES-005` | `TASK-003, TASK-010, TASK-011` | `TEST-001` |
| `EV-104, 213` `[v1: 303, 423]` | `REQ-005` | `ADR-001` | `DES-002` | `TASK-011, TASK-012` | `TEST-002` |
| `EV-125, 126, 613` | `REQ-006` | `ADR-003` | `DES-004` | `TASK-009, TASK-014` | `TEST-001, TEST-005` |
| `EV-225, 615` `[v1: 309, 316]` | `REQ-007` | `ADR-002` | `DES-005` | `TASK-010, TASK-012` | `TEST-012` |
| `EV-117, 119, 513–515, 720` `[v1: 406]` | `REQ-008` | `ADR-003` | `DES-004` | `TASK-009, TASK-014` | `TEST-004, TEST-005` |
| `EV-124, 214, 229` `[v1: 426]` | `REQ-009` | `ADR-003` | `DES-002, DES-004` | `TASK-009, TASK-011` | `TEST-005` |
| `EV-116, 611` `[v1: 403, 416]` | `REQ-010` | `ADR-004` | `DES-006` | `TASK-008` | `TEST-005, TEST-007` |
| `EV-116` `[v1: 415–417]` | `REQ-011` | `ADR-004` | `DES-004, DES-006` | `TASK-008, TASK-009` | `TEST-007` |
| `EV-124, 128` | `REQ-012` | `ADR-003` | `DES-005` | `TASK-010` | `TEST-001, TEST-005` |
| `EV-701–708, 712` `[v1: 401, 403, 405]` | `REQ-013` | `ADR-004` | `DES-001` | `TASK-007` | `TEST-006` |
| `EV-501, 504, 510, 516–519, 524` `[v1: 117, 406, 407, 410]` | `REQ-014` | `ADR-003` | `DES-005` | `TASK-010` | `TEST-004, TEST-012` |
| `EV-713` `[v1: 402, 408]` | `REQ-015` | `ADR-004` | `DES-001` | `TASK-007` | `TEST-008` |
| `EV-222` `[v1: 423]` | `REQ-016` | `ADR-001, ADR-002` | `DES-002, DES-003` | `TASK-011, TASK-013` | `TEST-009` |
| `EV-627, 628, 631, 713` `[v1: 231, 328, 329, 402, 424]` | `REQ-017` | `ADR-004, ADR-005` | `DES-001, DES-007` | `TASK-002, TASK-015, TASK-016` | `TEST-003, TEST-010` |
| `EV-714–717, G-001, G-007` `[v1: 420, 421]` | `REQ-018` | `ADR-005` | `DES-007` (optional) | `TASK-018` | `TEST-011` |

