# Solution Architecture Comparison, Original Concept Selection & MADR v4.0 ADRs (Merged v1 + v2)

> **Merge Notice (Zero Information Loss)**: Combines the full **v1 concept/Pugh/MADR v4.0 detail** (`research_workspace(2)`) with **v2 primary-verified TCO numbers, Track E dual-guarantee ADR-003 rewrite, Fly.io Free/no-`bom` ADR-004 update, and primary legal ADR-005 update** (`research_workspace(1)`). Superseded v1 figures are preserved explicitly for audit history.

- **Linked Artifacts**: [00_research_brief.md](00_research_brief.md) | [01_evidence_synthesis_mlr.md](01_evidence_synthesis_mlr.md) | [verification_report.md](verification_report.md) | [verification_report_v2.md](verification_report_v2.md)
- **Status**: Proposed (grounded in `140/161 = 87.0%` active full-text SHA-256 verified primary sources; Sprint-0 spikes gate final transport & TTS provider binding)

---

## 1. Original Concept Selection Matrix (Track 2: Voice-First NPC)

*Differentiating against existing phone murder-mystery demos like Dial-a-Mystery (`[EV-428]`) by making **bilingual Hinglish code-switching** and **telephony diegesis** core gameplay mechanics.*

| Criterion (Weight) | A. Generic Noir PI Desk | **B. *TRUNK 09*: Midnight Lost-and-Found Exchange** | C. Old Delhi Ghost Radio DJ | D. Mumbai Local Time-Loop Commuter |
| :--- | :---: | :---: | :---: | :---: |
| Voice-Only Telephone Native Fit (30%) | 3 | **5** (switchboard = literal phone!) | 4 | 3 |
| Bilingual EN/HI Code-Switching as Mechanic (25%) | 3 | **5** (guarded `en-IN` → rattled Hinglish tell) | 4 | 4 |
| Replayability & Call-Back Cliffhangers (25%) | 3 | **5** (3-call arc, DTMF vault extensions, trust meter) | 3 | 4 |
| Audio FX / Immersion w/ Low Scope (20%) | 3 | **5** (relay clicks, line static, rain bed, DTMF tones) | 5 | 3 |
| **Weighted Score (Max 5.0)** | **3.00** | **5.00** | **3.95** | **3.50** |

**Selected Concept — *TRUNK 09: The Midnight Lost-and-Found Exchange* (*Raat ka Exchange*)**:
Callers reach **Operator Meera Sen**, working the graveyard shift inside a rain-soaked 1994 railway lost-and-found & trunk-call switchboard (`Case File #047: The Brass Tiffin & the Missing 11:47 Local`). There are **zero menus and zero hold music** — just a crisp `3–4 s` AI/privacy disclosure, a rotary relay click, faint monsoon rain, and Meera answering mid-thought (*"Hello? Trunk 09... kaun bol raha hai? Wait—ye number kisne diya?"*). Her English-to-Hinglish code-switching acts as a **live emotional barometer** (clipped official Indian English when suspicious, warm/rattled Hinglish when trusted or cornered). DTMF keypad codes (`#` / 4-digit locker numbers) unlock cross-call audio tapes and vault clues, and HMAC-hashed caller state remembers you across 3 distinct episodic calls (`*0` resets your file cleanly for judges testing twice!).

---

## 2. Telephony & Voice Transport Comparison (Pugh & Weighted Matrix)

Baseline = **Option 0 (Status Quo: Naive webhook/IVR or single-prompt chatbot)**. Scores: Pugh (`+1`/`0`/`-1`), Weighted (`1–5`). *(Runway figures updated to v2 primary-verified ranges; v1 baseline figures in §2.1 below.)*

| Decision Driver | Weight | Opt 0: Status Quo | **Opt 1: Media Streams + Pipecat (Primary w/ Adapter)** | Opt 2: ConversationRelay Direct (Fallback) | Opt 3: Twilio Agent Connect (TAC) | Opt 4: Native S2S (Gemini Live / OpenAI RT) | Opt 5: Elastic SIP + LiveKit | Evidence |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| Two-Bucket Budget Runway (`$25` Twilio + `<$20/mo` AI) | 25% | 0 (3) | **+1 (5)** `712–1,305 m` | **-1 (2)** `303 min` cap | -1 (2) `<=303 m` + Mem fees | -1 (2) `197–222 m` (duplex) / `774–869†` (floor) | +1 (5) `712–1,305 m` (`5,300` TW) | `EV-231–234`, `S-602–S-609` |
| Noir Audio Immersion (Continuous Rain/Ducking/Foley) | 20% | 0 (1) | **+1 (5)** sample-level mix | 0 (3) seq `play` + v4 tags | 0 (3) seq `play` + v4 tags | +1 (4) expressive prosody | +1 (5) WebRTC DSP | `EV-215, 225, 229` |
| Turn-Taking, Barge-In & Ops Reliability | 20% | 0 (2) | 0 (3) DIY VAD/clear risk | **+1 (5)** ML EOT + reconnect | +1 (4) wraps CR + telemetry | 0 (2) `22%` silent bug | +1 (4) LiveKit VAD | `EV-104, 108, 113, 216, 219` |
| Hindi / Hinglish Quality & Tool Safety | 20% | 0 (1) | **+1 (5)** Sarvam OR EL + FSM | **+1 (4)** `multi` Nova-3 + EL v4 | +1 (4) inherits CR | 0 (3) self-corr fails | +1 (4) pluggable | `EV-114, 117, 124–128, 224` |
| Solo Build Velocity (33-Day Window) | 15% | 0 (4) | 0 (3) moderate | **+1 (5)** fastest MVP | 0 (3) extra SDK/abstraction | 0 (3) fragile EOL | -1 (1) SIP/NAT ops | `EV-207, 211, 212, 616` |
| **Pugh Net / Weighted Total (Max 5.0)** | **100%** | **0 / 2.15** | **+3 / 4.30** | **+2 / 3.70** | **+1 / 3.15** | **0 / 2.75** | **+3 / 3.95** | — |

### 2.1 Recomputed Primary-Verified Two-Bucket TCO & Transport Matrix (v2 Active)

**Non-Fungible Budget Buckets** (official primary docs `S-207`, `S-222`, `S-602`–`S-609`, `S-612`, `S-617`–`S-619`, `[VENDOR-REPORTED]`):
- **Twilio Credit**: `$25.00 − $1.15/mo` US local number = **`$23.85` net voice**.
- **Cloud + AI Bucket**: `$20.00/mo` — **`$20.00` net** on Fly.io **Free plan** (`$5/mo` usage credit w/ card, `S-609`), or **`$17.81` net** at Fly.io **`$2.19/mo` list**. Neon Postgres Free = `$0.00/mo` (`S-612`).

| Stack Option | Twilio ($/min) | AI ($/min) | Combined ($/min) | Max Min on `$25` TW | Max Min on `$20` AI (`$2.19` / `$0` Fly) | **Hard Cap** | Notes |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Opt 1a: MS + Pipecat + Sarvam (`₹84/$`) + `gpt-4.1-mini` + Bulbul V4F** | `$0.0129` | `$0.01773` | `$0.03063` | `1,848` | `1,004 / 1,127` | **`1,004–1,127 min`** | Needs `8→16 kHz` STT resample (`S-618`) & native script (`S-619`) |
| **Opt 1b: MS + Pipecat + Sarvam (`₹92.65/$`) + `gpt-6-luna` + Bulbul V4F** | `$0.0129` | `$0.01532` | `$0.02822` | `1,848` | `1,162 / 1,305` | **`1,162–1,305 min`** | `gpt-6-luna` 4× cheaper (`S-602`); Hinglish unbenchmarked |
| **Opt 1c: MS + Pipecat + DG Nova-3 PROMO + `gpt-4.1-mini` + EL `v4 Turbo`** | `$0.0129` | `$0.02498` | `$0.03788` | `1,848` | `712 / 800` | **`712–800 min`** | DG **`$200` free credit** (`S-603`)! (`627/704` at list `$0.0092`) |
| **Opt 2: ConversationRelay Direct + `gpt-4.1-mini`** | `$0.0785` | `$0.00118` | `$0.07968` | **`303`** | `15,042 / 16,891` | **`303 min`** | `A2` if EL unbundled = `$0.09768/min` (`G-003`) |
| **Opt 3: Twilio Agent Connect (TAC)** | `>= $0.0785` | `+ Memory` | `>= $0.0797` | `<= 303` | — | **`<= 303 min`** | Adds managed Memory fees (`EV-233`), no core Gemini Live |
| **Opt 4a: Gemini Live 1 (single-pass floor†)** | `$0.0129` | `$0.02300†` | `$0.03590` | `1,848` | `774 / 869`† | **`774–869† min`** | Floor omits thinking/multi-turn re-reads; `22%` silent bug |
| **Opt 4b: Gemini Live Duplex 1 (flat)** | `$0.0129` | `$0.09000` | `$0.10290` | `1,848` | `197 / 222` | **`197–222 min`** | Exceeds `<$20/mo` fast (`S-608`) |
| **Opt 5: Elastic SIP + LiveKit** | `$0.0045` | `$0.015–$0.025` | `$0.020–$0.030` | `5,300` | `712–1,305` | **`712–1,305 min`** | SIP/NAT/TLS ops overhead too high for solo build |

### 2.2 Historical v1 Setup Effort, Risk & Reversibility Table (`[v1 Baseline — Track C Snippets]`)

| Option | Est. Setup Effort | v1 Est. Cost / Min (TW + AI) | v1 Hard Cap (`$23.85` TW / `$17.81` AI) | Top Downside Risk | Reversibility |
| :--- | :---: | :---: | :---: | :--- | :---: |
| Opt 0: Status Quo | 1 day | `~$0.01/min` | N/A | Fails judging (robotic, leaks spoilers) | High |
| **Opt 1a (v1): MS + Pipecat + Sarvam** | **5–7 days** | `$0.0129 + $0.0180 = $0.0309` | `990 min/mo` (`$12.61` @ 300m) | DIY barge-in/echo bugs; Sarvam RTT & intl card `[SPIKE]` | **High** (via Adapter!) |
| **Opt 1b (v1): MS + Pipecat + DG + EL Flash** | **5–7 days** | `$0.0129 + $0.0284 = $0.0413` | `627 min/mo` (`662` @ DG low) | Higher AI cost vs Sarvam; DIY barge-in tuning | **High** (via Adapter!) |
| **Opt 2 (v1): ConversationRelay Direct + `gpt-4.1-mini`** | **2–3 days** | `$0.0785 + $0.0012 = $0.0797` | `303 min` total (A1) | Public number exhausts `$25` TW credit; no ambient bed; `C-004` | **High** (via Adapter!) |
| Opt 3 (v1): Twilio Agent Connect (TAC) | 3–5 days | `>= $0.0797` + Memory | `<= 303 min` | Extra managed billing & no Gemini Live core extra | Medium |
| Opt 4 (v1): Native S2S (Gemini Live / OpenAI RT) | 3–5 days | `$0.0129 + $0.0500 = $0.0629` | `356 min/mo` (mid) *(superseded by `S-608`)* | `22%` silent tool-call bug; EOL previews; quadratic cost | Low |
| Opt 5 (v1): Elastic SIP + LiveKit | 10–14 days | `$0.0045 + $0.0180+` | `~990 min/mo` | SIP/NAT/TLS complexity blows solo schedule | Low |

*(All v1 Track C component figures were `[ASSUMPTION — NEEDS SPIKE]`; unrounded `gpt-4.1-mini` = `$0.001184/min`, Fly.io list = `$2.19/mo`, US local number = `$1.15/mo`.)*

---

## 3. Architecture Decision Records (MADR v4.0)

### ADR-001: Dual-Adapter Transport — Media Streams + Pipecat (BSD 2-Clause) Primary; ConversationRelay Direct Fallback

```yaml
status: proposed
date: 2026-12-23
updated: v2 (with S-603, S-605, S-606, S-616, S-618, S-619)
decision-makers: Project Owner / Lead Engineer
consulted: Track A–G Research & Gate 2 Isolated Verifiers (v1 + v2)
```

- **Context & Problem Statement**: Our Voice-First Noir NPC needs continuous 8 kHz μ-law switchboard atmosphere, Hindi/English/Hinglish code-switching, low latency, and safe judge-testing runway inside a `$25` Twilio credit + `<$20/mo` AI/cloud ceiling (`[EV-231, EV-232, S-609]`). ConversationRelay provides verified managed ML turn detection and ElevenLabs `-v4` acting tags (`[EV-216, EV-219, EV-225]`) but hard-caps `$25` credit at `~303 min` and documents no ambient mixing parameter (`[EV-215]`).
- **Decision Outcome**: Build `MysteryEngine`, `GuardrailLayer`, and `StateStore` behind a thin `VoiceTransportAdapter` interface. **Primary = Media Streams (`$0.0129/min`) + Pipecat (BSD 2-Clause, `S-616`)**, pairing either **Sarvam `Saaras V4` + `Bulbul V4 Flash`** (with `8 kHz → 16 kHz` resampling for STT per `S-618`, native script per `S-619`) or **Deepgram `Nova-3` promo (`$0.0058/min` + `$200` free credit, `S-603`) + ElevenLabs `v4 Turbo` (`$0.04/1k`, `S-605`)** after Sprint-0 bake-off. **Fallback = ConversationRelay Direct (`$0.0785/min`, `303 min` cap)** toggled via `TRANSPORT_MODE` if Sprint-0 DIY barge-in/VAD fails acceptance OR total expected call volume stays `<250 min`.
- **Consequences**:
  - **Good**: **`2.3×–4.3×` more callable minutes (`712–1,305` vs `303`)** (`1,848 min` TW ceiling vs `303 min`, up to `6×` on Twilio bucket alone); true continuous Noir rain/relay-click soundscape + ducking (`[EV-229]`); current models (`Nova-3` / `v4 Turbo` / `Saaras V4`) vs CR Nutrition Facts lag (`Nova2` / `Flash 2 & 2.5`); zero lock-in to `C-004` billing ambiguity.
  - **Bad**: Adds **~3–4 days** of DIY barge-in, echo-prevention, and `clear`-event queue-flush engineering (`[EV-104, EV-303]`); Sarvam streaming requires `8→16 kHz` resampling (`S-618`); lacks Twilio's built-in `applicationReconnect` buffer (`[EV-216]`) so reconnect resilience moves to app state keyed by `CallSid`.
  - **Neutral**: Maintaining the thin adapter (~150 LOC) imposes mild interface discipline while protecting schedule against Sprint-0 surprises.
- **Steelman of Fallback (ConversationRelay Direct)**: If total build + judge calls remain `<100` three-minute calls (`300 min`) and sequential `play` stingers (`rotary_click.mp3`, `beep.mp3`) + ElevenLabs `-v4` `[whispering]`/`[sighs]` tags satisfy the Noir vibe, Option 2 is **objectively faster (2–3 days)** and carries **far lower turn-taking bug risk** thanks to verified `turnDetection`, `ignoreBackchannel`, `echoPromptFiltering`, and `applicationReconnect` (`[EV-216, EV-218, EV-219, EV-225]`).
- **Confirmation**: `TEST-001` (20-turn Hinglish PSTN bake-off) + `TEST-002` (barge-in flush `<=400 ms` across 10 interruptions).
- **Revisit Trigger**: Switch active adapter to ConversationRelay Direct if Sprint-0 shows Media Streams barge-in FPR `>15%`, flush `>400–450 ms`, or E2E P50 `>1,400 ms` after tuning.
- **Linked Evidence**: `EV-104`, `EV-115`, `EV-206–219`, `EV-224–225`, `EV-229`, `EV-231–234`, `EV-303`, `EV-328`, `EV-334`, `S-603`, `S-605`, `S-606`, `S-616`, `S-618`, `S-619` | **Conflicts**: `C-001`, `C-004`, `C-005`.

---

### ADR-002: Cascaded Streaming Pipeline + Compact Tool-Calling LLM (Reject Pure S2S as P0)

```yaml
status: proposed
date: 2026-12-23
updated: v2 (with S-602, S-608, S-719)
```

- **Context & Problem Statement**: Should *TRUNK 09* use native speech-to-speech (`Gemini Live` / `OpenAI Realtime`) or a cascaded streaming pipeline (`STT → LLM → TTS`)?
- **Decision Outcome**: Choose **Cascaded Streaming** (`Sarvam Saaras V4` **or** `Deepgram Nova-3 multi` → **`gpt-4.1-mini`** or Sprint-0-tested **`gpt-6-luna`** [`S-602`, 4× cheaper!] → `Sarvam Bulbul V4 Flash` **or** `ElevenLabs v4 Turbo / Flash v2.5`; final STT/TTS chosen by Sprint-0 blind native-ear A/B test per `C-006`). *(Note: `gpt-4o-mini` also noted in v1 baseline.)*
- **Consequences**:
  - **Good**: Eliminates `Gemini Live 3.1`'s **`22%` (`46.7%` hard) silent tool-call turns** (`[EV-113]`); avoids `gemini-live-duplex-1` flat **`$0.09/min`** cap (`197–222 min`, `S-608`) and cuts AI cost vs v1 S2S midpoint (`$0.015–$0.025/min` vs `$0.050/min`, `[EV-327]`); gives deterministic text access for `<20 ms` guardrails, Devanagari Unicode normalization (`[EV-128]`), and exact-canary bug tripwires; smaller LLMs match frontier models on persona fidelity (`PersonaGym`, `[EV-131]` *abstract only*).
  - **Bad**: Higher cumulative turn-gap share (**`32.5%` cascaded vs `13.2%` GPT-4o / `11.8%` Moshi** in `Talking Turns`, `EV-729`), mitigated via diegetic `relay_click` masking; cannot match single-model expressive voice laughs/breaths as effortlessly as native S2S; requires phrase-boundary chunking to protect TTS prosody.
  - **Neutral**: Final TTS pick MUST rely on native-ear Hinglish A/B listening, not scalar `LLM-WER`, due to `PSP v1` `FAD`/`WER` inversion (`[EV-125, EV-126]`).
- **Steelman of Native S2S**: Delivers unmatched spontaneous breathiness, laughter, and emotional timbre with zero STT transcript bottleneck — ideal if a future v2 adds a speech-guarantee watchdog and higher budget.
- **Revisit Trigger**: Revisit S2S only if production GA models fix silent tool-call turns (`<2%`) and drop effective audio cost `<$0.02/min`.
- **Linked Evidence**: `EV-107`, `EV-108`, `EV-111–115`, `EV-123–128`, `EV-131`, `EV-311–312`, `EV-316–324`, `EV-326–327`, `S-602`, `S-608`, `S-719`, `EV-729` | **Conflicts**: `C-003`, `C-006`.

---

### ADR-003: Deterministic FSM + Structural Non-Exposure + Bounded Semantic Containment *(Loophole #2 Fix!)*

```yaml
status: proposed
date: 2026-12-23
updated: v2 (REWRITTEN from track_E_leakage.md S-501–S-515)
```

- **Context & Problem Statement**:
  - *v1 Baseline*: Prompt-only NPC secret bans leaked **`3/30 (10%)`** under single-turn attacks (`[EV-117]`), and `OWASP LLM07:2025` (`[EV-406]`) warns system prompts are not security boundaries. Hindi proper nouns also cause **`24.4–63.2%` ASR WER spikes** (`[EV-124]`), breaking exact-match clue detection. So v1 proposed a deterministic `MysteryStateMachine` (`Structured Cognitive Loop`, `[EV-119]` *abstract only*) and claimed **`"0% spoiler leak"`** — while still passing `forbidden_topics[]` into the Scene Block and adding a 5-word canary scanner.
  - *v2 Remediation (`F-3` Fix)*: Full-text Track E evidence (`S-501`–`S-515`, 15 arXiv HTML papers) proves **omitting exact literals prevents verbatim string leakage only** — it does **not** stop paraphrasing/encoding (`Gandalf` Level D: `2.9–6.4%`, `[EV-502, 504]`), multi-turn sycophancy (`17.7% → 86.2%`, `[EV-506]`), yes/no binary search (`EV-508–509`), confirmation oracles (**`7.75×` odds**, `[EV-510]`), Hinglish/Roman-Hindi bypass (**`8.3×` drop** on OpenAI Moderation, `[EV-524]`), or **Pink Elephant negative-prompt priming** (`13%` GPT-4 residual, `[EV-513–515]`). Furthermore, **`0/30` = `≤ 9.50%` (1-sided 95%) / `≤ 11.57%` (2-sided 95%)**, never `0%` (`[EV-520]`).
- **Decision Outcome**: Implement a neuro-symbolic deterministic Python **`MysteryStateMachine`** (owning all clue unlocks, trust/suspicion scores, call-count arc `Call 1 → 2 → 3`, DTMF vault codes, and endings; matching spoken clue entities via Devanagari `NFC` + fuzzy/phonetic matching + DTMF fallback `[EV-124, EV-128]`), enforcing a **two-part security guarantee** (zero `"0% semantic leak"` claims!):
  1. **Structural Non-Exposure (`0` locked literals verified deterministically)**: Locked PINs, culprit ID, unreleased endings, **AND all `forbidden_topics[]` / negative-constraint entity names** are completely excluded from every LLM prompt, tool schema, and `rolling_summary` — verified across all 14 FSM serialized payloads.
  2. **Bounded Empirical Semantic Containment (`TEST-004` v2, `n=100` multi-turn sessions)**: Positive-only `allowed_facts[]` + uniform uncertainty for unknown entities + information-budgeted clues (ambiguous across `≥3` suspects) + Hinglish/Roman-Hindi/CMP/sycophancy/confirmation red-team suite, reporting exact **Clopper-Pearson 95% upper bounds** (`0/100` → **`≤ 2.95%` 1-sided / `≤ 3.62%` 2-sided**; prod stretch `n=300` → `≤ 0.99% / ≤ 1.22%`).
  - Reframe exact-match canary check strictly as a **`CRITICAL_PROMPT_BUG` serialization tripwire** with uniform line-static fallback (never marketed as a semantic spoiler wall or differential oracle!).
- **Consequences**:
  - **Good**: Scientifically honest, eliminates Pink Elephant priming & confirmation oracles, structurally prevents verbatim literal leaks; eliminates state corruption across self-corrections or hallucinations; makes mystery progression 100% unit-testable.
  - **Bad**: Requires authoring positive-only scene beats (~12–15 nodes) & running a `100`-session multi-turn Hinglish eval (plus manual spot-review given **`16%` judge FN rate**, `EV-504`); overly rigid transitions can feel scripted if LLM phrasing isn't tuned.
  - **Neutral**: Language mix (`en-IN` ratio vs Hinglish ratio) is deterministically steered from the FSM's `trust_level` and `tension_level`.
- **Confirmation**: `TEST-004` v2 (3-tier `n=100` multi-turn Hinglish/sycophancy/confirmation suite; *replaces legacy v1 `0/30` test*) + `TEST-005` (fuzzy/DTMF clue unlock unit tests).
- **Linked Evidence**: `EV-116`, `EV-117`, `EV-118`, `EV-119`, `EV-124`, `EV-128`, `EV-406`, `EV-407`, `EV-501–525` (`S-501–S-515`) | **Conflicts**: `C-007` (v2), `C-009` (v1), `C-011` (v1 `C-007`).

---

### ADR-004: Always-On Fly.io (`iad` or `sin`, NOT `bom`!) + Neon Free + HMAC Zero-PII State

```yaml
status: proposed
date: 2026-12-23
updated: v2 (with S-609, S-612, S-617, S-620, S-715)
```

- **Context & Problem Statement**: Judges cold-call the published number unpredictably across Feb 4–16, 2027 (`[EV-201]` `[UNVERIFIED]`). Free-tier sleep (Render 15-min spin-down, Supabase 7-day auto-pause) kills first impressions (`[EV-332, EV-424]`). Storing raw phone numbers/audio triggers CIPA & DPDP risks (`[EV-415, EV-416]`).
- **Decision Outcome**: Deploy FastAPI on **Fly.io Free plan (`$0/mo` with `$5/mo` usage credit, card required, `S-609`)** or `$2.19/mo` list, `shared-cpu-1x` 256MB, **`min_machines_running = 1`**, 30s WS heartbeat (`S-620`), in **`iad` (Ashburn, VA)** for US Twilio edge or **`sin` (Singapore)** if closer to Sarvam — **`bom` (Mumbai) is absent from Fly.io's 17 active regions (`S-617`)!** *(`[v1 Baseline]` assumed `iad` vs `bom` and `$2.19/mo` hard fee.)* Pair with **Neon Postgres Free** (`1 GB`, `100 CU-hrs/mo`, 5-min scale-to-zero; `S-612`, wake latency to be measured in Sprint 0), warmed via `SELECT 1` during WS `start`/`setup`. Key state by **HMAC-SHA256 hashed `From`** (zero raw phone numbers, zero raw audio recording) + in-memory/Upstash Redis rate & spend-cap circuit breakers. Enforce **`X-Twilio-Signature` on HTTP `/twiml` AND initial WS handshake (`S-715`)** + single-use `<Parameter>` token binding + Console **Predictive & Generative AI/ML Features Addendum** prerequisite (`S-715`, `EV-709`).
- **Consequences**:
  - **Good**: Zero cold-call timeouts; `$0/mo` on Fly Free plan leaves full `$20.00/mo` AI runway (`$17.81` at list price); clean privacy-by-design posture for US CIPA & India DPDP Rules 2025.
  - **Bad**: Card required for Fly Free plan (or `$2.19/mo` list); Neon wakes after 5 min idle (hidden inside `3–4 s` upfront disclosure; measure exact wake ms in Sprint 0).
  - **Neutral**: Global daily spend cap circuit breaker protects `$25` Twilio + `$20` AI ceiling automatically (`[EV-402, EV-408, EV-713]`).
- **Linked Evidence**: `EV-302`, `EV-328–333`, `EV-402`, `EV-408`, `EV-415–417`, `EV-424`, `S-609`, `S-612`, `S-617`, `S-620`, `S-715`, `EV-708–709`, `EV-712–713` | **Conflicts**: `C-010`.

---

### ADR-005: 100% Inbound US Local PSTN Only (Primary Legal Basis Updated v2)

```yaml
status: proposed
date: 2026-12-23
updated: v2 (with S-708–S-710, S-712–S-714, S-716, S-720)
```

- **Context & Problem Statement**: Outbound AI calls trigger FCC TCPA consent rules, US A2P 10DLC SMS eats upfront fees + approval wait, India TRAI TCCCPR 2025/DLT blocks casual 10-digit commercial SMS (`[EV-418, EV-419]`), and India toll-free costs `$20/mo + $0.3041/min` (`[EV-235]`).
- **Decision Outcome**: Use **one US Local Twilio Number (`$1.15/mo`, `$0.0085/min` inbound)** (`S-207`, `[EV-231]`), lock **outbound dialing OFF** (`DialingPermissions`, `S-720`), zero outbound clue SMS (**US A2P 10DLC**: Sole Prop = **`$4` brand + `$15` vetting + `$2/mo`**, Standard = **`$44 + $15 + $1.50–$10/mo`**, `"<1 wk"` approval, `S-710`; *`[v1 Baseline]` estimated `~$20–25` + `5–7` business days*), and deliver all clues **in-call** (plus optional zero-SMS companion read-only web case-file page unlocked via spoken/DTMF 4-digit code — and optional browser WebRTC test dialer for India callers if permitted by Devpost rules `G-001`/`G-007`). Primary legal basis corrected in v2:
  - **FCC `24-17`** (`S-714`, adopted Feb 2 / released Feb 8, 2024): bars outbound AI voices w/o consent; **no express inbound safe-harbor sentence** — inbound exclusion rests on `"make"`/`"initiate"` under 47 U.S.C. § 227(b)(1)(A).
  - **Colorado `SB26-189`** (`S-713`, signed May 14, 2026, eff. Jan 1, 2027): repeals & reenacts `SB24-205`, narrowing to *consequential-decision ADMT* (**excludes** free mystery NPC!).
  - **CA `BPC § 17941`** (`S-708`): `"online"` commercial/electoral bots — keep brief `3–4 s` upfront AI disclosure as safe harbor + transparency.
  - **India DPDP Rules 2025 / TRAI 2025**: flagged manual check gap (`403`/`SSL`, `G-005`) before any commercial India deployment.
- **Consequences**:
  - **Good**: Instant compliance clarity under FCC `24-17` & CO `SB26-189`; preserves `~$23.85` of `$25` Twilio credit; eliminates toll-fraud/IRSF blast radius.
  - **Bad**: No real-world SMS clue pushes to callers' phones; India PSTN callers pay international dialing rates unless using the optional WebRTC dialer.
- **Linked Evidence**: `EV-231`, `EV-235`, `EV-236`, `EV-402`, `EV-411–412`, `EV-418–421`, `S-708–710`, `S-712–714`, `S-716`, `S-720` | **Conflicts**: `C-008`.

