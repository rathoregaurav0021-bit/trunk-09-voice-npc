# Multivocal Evidence Synthesis: *TRUNK 09* Production-Standard Voice-First NPC (Merged v1 + v2)

> **Merge Notice (Zero Information Loss)**: This document combines the full **v1 baseline synthesis** (`research_workspace(2)`) and the **v2 primary-verified remediation** (`research_workspace(1)`). Active architectural facts reflect **v2** (140/161 = `87.0%` full-text SHA-256 verified); superseded v1 assumptions/claims are retained verbatim and tagged `[SUPERSEDED by v2]` or `[v1 Historical Baseline]` for complete auditability.

- **Linked Brief**: [00_research_brief.md](00_research_brief.md)
- **Active Master Ledger**: [evidence_ledger.jsonl](evidence_ledger.jsonl) — **`228` combined unique records** (`161` active v2 claims across `98` unique primary sources, **`140/161 = 87.0%` full-text SHA-256 verified**, up from `52/137 = 38.0%` in v1; plus `67` superseded v1 Track C/D snippet records retained with `ledger_status: "superseded_v1"`, and `v1_previous_values` preserved on all `38` updated overlapping claims; **`0` `vertexaisearch` redirects in active v2**, **`0` retractions**, **`0` IPI leaks**).
  - Exact v1 snapshot: [knowledge_base/superseded_snippet_ledger_v1.jsonl](knowledge_base/superseded_snippet_ledger_v1.jsonl) (`137` claims)
  - Exact v2 snapshot: [knowledge_base/evidence_ledger_v2_active.jsonl](knowledge_base/evidence_ledger_v2_active.jsonl) (`161` claims)
- **Gate 2 Verification v1**: **`PASS_WITH_DOWNGRADES`** (isolated verifier run `ea73e0a7-6470-4db9-99b9-33e0967af5af` + bounded repair pass; see [verification_report.md](verification_report.md)) — `50` full-text `SUPPORTED` claims across `28` unique full-text SHA-256 archived sources (`52/137` verified post-repair; `13` arXiv abstracts qualified per abstract only; `72` snippet-only / 403 claims flagged `[ASSUMPTION — NEEDS SPIKE]`).
- **Gate 2 Verification v2**: **`PASS_WITH_DOWNGRADES`** on Tracks E/F/G (isolated verifier `66fde9af-a351-43bb-a055-3edf88334539`; see [verification_report_v2.md](verification_report_v2.md)) — `88/91` E/F/G claims full-text manually & SHA-256 verified; legacy `EV-1xx`/`EV-2xx` formatting items noted transparently.

---

## 1. Executive Synthesis (v2 Primary-Verified Findings + v1 Core Tensions)

Designing a **live, bilingual (English & Hindi / Hinglish), Mystery/Noir Voice-First NPC** that callers genuinely want to call back — while remaining production-standard inside a **`$25` Twilio credit + `<$20/mo` cloud & AI API budget** — exposes four structural tensions where peer-reviewed evidence (*White / arXiv*) and live telephony practice (*GL-1 / GL-2*) agree sharply against marketing intuition.

1. **Latency & Turn-Taking Floor (Sub-500 ms Claims Do Not Hold on Polite PSTN Calls)**: Human turn gaps average **`+208 ms`** (`+7` to `+469 ms` across 10 languages; `[EV-101]`) because listeners project endings `~151 ms` early (`[EV-103]`). Yet independent benchmarks prove accurate low-false-positive end-of-turn (EOT) detection alone consumes **`368–1,017 ms`** (`TurnBench`, `[EV-104–106]`). Independent full-HTML paper *Talking Turns* (`S-719`, `[EV-729]`, **v2**) measures speaker-turn gaps at **`32.5%`** of cumulative duration (cascaded) vs **`13.2%`** (GPT-4o) vs **`11.8%`** (Moshi). Fast acoustic VAD (`282 ms`) cuts callers off on **`45.8–52.5%`** of non-ending pauses (`[EV-104]`). On live PSTN telephony, real systems land around `~680–780 ms` P50 (`1,150–1,300+ ms` P95) when tightly tuned, and `1.2–1.7 s` P50 on managed platforms, with scale-to-zero cold starts adding `1,200–2,000 ms` on Turn 1 (`[EV-422, EV-423, EV-424, EV-425]` — *v1 snippet-level `[ASSUMPTION]`*). Mask pauses with **non-verbal diegetic switchboard SFX** (rotary clicks, switchboard static), NOT Ultravox-style verbal filler spam, which triggered **`47.9%` interruptions** (`[EV-115]`).
2. **Primary-Verified Cost & Transport Choice (Supersedes Snippet v1 Assumptions)**: Re-fetching 20 official primary pages (`S-601`–`S-620`, **v2 Track F**) flips multiple v1 assumptions:
   - **Fly.io `bom` (Mumbai) is gone** (`S-617`) — deploy in **`iad`** (Ashburn, VA) or **`sin`** (Singapore). *(`[v1 Baseline]` assumed `iad` vs `bom`.)*
   - **Fly.io Free Plan** gives **`$5/mo` usage credit** w/ card (`S-609`), eliminating the `$2.19/mo` compute deduction. *(`[v1 Baseline]` deducted `$2.19/mo` leaving `$17.81` net AI.)*
   - **Deepgram Nova-3 `multi` promo** is **`$0.0058/min` + `$200` free credit** (`S-603`, 37% cheaper than list `$0.0092/min`).
   - **OpenAI `gpt-6-luna`** (`$0.10/$0.50/$0.01`, `S-602`) is 4× cheaper than `gpt-4.1-mini` (`$0.40/$1.60/$0.10`).
   - **ElevenLabs `v4 Turbo`** (`$0.04/1k`, 90+ langs, audio tags) is live (`S-605, S-606`).
   - **Sarvam `Saaras V4`** streaming expects **`16 kHz` PCM/WAV** (`S-618` — must resample from Twilio 8 kHz μ-law!) and `Bulbul V4 Flash` (`₹2.00/1k`) requires native Devanagari+Latin script (`S-619`).
   - **Plain `gemini-2.5-flash` vanished** from pricing (`S-608`): `gemini-live-duplex-1` = flat **`$0.09/min`** (`197–222 min` cap), `gemini-live-1` single-pass floor = **`$0.023/min`** (excluding thinking/multi-turn re-reads). *(`[v1 Baseline]` cited `$0.03–$0.07/min`, arithmetic midpoint `$0.050/min` → `356 min` max AI budget; `[EV-326, EV-327]` `[SUPERSEDED by v2]`.)*
   - **Media Streams (`$0.0129/min`) + Pipecat (BSD 2-Clause, `S-616`)** delivers **`712–1,305 min/mo`** (`2.3×–4.3×` ConversationRelay's `303 min` cap) and true continuous rain mixing (`[EV-215, 229, 232]`).
3. **Why Native S2S Is Not a Free Win Over Cascaded Streaming**: On `Full-Duplex-Bench v1` and `v3`, ultra-fast S2S `Moshi` (`112 ms` latency) hijacks **`98.9–100%`** of speaker pauses (`[EV-108]`); `Gemini Live 3.1` finishes fast (`4.25 s` multi-step task) yet emits **zero speech on `22%` of turns (`46.7%` hard)** while firing tool calls `86%` of the time (`[EV-113]`); and **every** tested model struggles with mid-utterance self-corrections (`GPT-Realtime` `0.588`, `Gemini 3.1` `0.353`, batch Whisper cascade `0.176`; `[EV-114]`). Cascaded streaming with a compact, reliable tool-calling LLM wins (`PersonaGym` shows GPT-4.1 ≈ LLaMA-3-8B on persona fidelity; `[EV-131]` *per abstract only*).
4. **Why `"0% Spoiler Leak"` Was Wrong — Replaced by Dual Guarantees (`track_E_leakage.md`, 15 Full-Text arXiv Papers, v2)**:
   - *(`[v1 Baseline]` claimed deterministic FSM omission prevented leaks because `ProvSec 2025` showed prompt-only secret prohibitions leaked `3/30` (`10%`) under single-turn social-engineering or dream-framing attacks on a 3.8B model `[EV-117]`, aligned with `Structured Cognitive Loop` `[EV-119]` and `OWASP LLM07:2025` `[EV-406]`.)*
   - **v2 Correction**: Removing exact secret strings prevents *verbatim* leakage **only**. It cannot stop **paraphrase/encoding bypasses** (`Gandalf` Level D: `2.9–6.4%`, `[EV-502]`), **multi-turn sycophancy** (`17.7% → 86.2%`, `[EV-506]`), **yes/no binary search** (`90%` report recovery in 20 turns, `[EV-508]`), **confirmation oracles** (**`7.75×` odds**, `[EV-510]`), **Pink Elephant priming from `forbidden_topics[]`** (`0.33→0.36`, `13%` GPT-4 residual, `[EV-513–515]`), or **Hinglish/Roman-Hindi bypass** (**`8.3×` drop** on OpenAI Moderation, `[EV-524]`). Exact Clopper-Pearson math proves **`0/30` = `≤ 9.50%` (1-s) / `≤ 11.57%` (2-s) 95% CI**, NOT `0%` (`[EV-520]`).
   - **Fix**: **Structural Non-Exposure** (`0` locked literals + **delete `forbidden_topics[]`**) + **Bounded Empirical Semantic Containment** (`TEST-004` v2, `n=100` → `≤ 2.95% / ≤ 3.62%` 95% CI) + canary check reframed as a **`CRITICAL_PROMPT_BUG` tripwire**.
5. **Primary-Verified Security & Legal Framework (`track_G_primary_security_legal.md`, 20 Official Files, v2)**:
   - **Colorado `SB26-189`** (`S-713`, signed May 14, 2026, eff. Jan 1, 2027) **repealed & reenacted `SB24-205`**, narrowing to consequential-decision ADMT (free mystery game excluded!).
   - **FCC `24-17`** (`S-714` PDF, adopted Feb 2 / released Feb 8, 2024) has no express inbound safe-harbor quote — inbound exclusion rests on `"make"`/`"initiate"` under 47 U.S.C. § 227(b)(1)(A).
   - **CA `BPC § 17941`** (`S-708`) covers `"online"` commercial/electoral bots.
   - **Twilio confirms `X-Twilio-Signature` IS sent on the ConversationRelay WS handshake** (`S-715`) + mandatory Console **Predictive & Generative AI/ML Features Addendum**.
   - **A2P 10DLC** costs `$4/$15/$2` Sole Prop (`$19` upfront) / `$44/$15` Standard (`$59` upfront), `"<1 wk"` (`S-710`).
   - **India DPDP/TRAI** (`403`/`SSL`) and **Devpost** (`403`) stay honestly flagged as manual browser checks (`G-001`, `G-005`).
6. **Hindi / English (Hinglish) Telephony Constraints**: Named entities spike Hindi ASR errors (`Google Chirp` **`63.2%` WER** vs `IndicASR M3` **`24.4%`** on 16 kHz `LAHAJA`; `[EV-124]`), while Devanagari Unicode canonicalization trims real Hinglish `tcpWER` (`19.61% → 19.27%`; `[EV-127, EV-128]`). For TTS, `PSP v1` (`n=20` Hindi wavs) shows retroflex/aspiration collapse is largely solved (`0–4.5%`), yet **WER reverses native-ness (`FAD`)**: `Sarvam Bulbul` (`211.8`) leads native-ness while `ElevenLabs v3` (`227.5`, `0.006` WER) leads intelligibility (`[EV-125, EV-126]`). Crucially, Twilio's **`$25` credit bucket** (`$23.85` after `$1.15/mo` US local number; `[EV-231]`) caps **ConversationRelay** (`$0.0785/min`; `[EV-232]`) at **`~303 min`**, whereas **Media Streams** (`$0.0129/min`; `[EV-231, EV-232]`) yields **`~1,848 min`** Twilio runway and unlocks sample-level 8 kHz μ-law ambient rain/switchboard audio mixing (`[EV-229]`).

---

## 2. Thematic Findings (Detailed Evidence from v1 + v2)

### 2.1 Voice Turn-Taking, Endpointing & PSTN Latency Reality
- Cross-linguistic human response gaps average **`+208 ms`** (`+7` to `+469 ms` across 10 languages, excluding Hindi; `[EV-101]`), while speech formulation requires **`>600 ms`** — forcing predictive turn projection (`[EV-102]`).
- Human smooth transitions start median **`151 ms` before** utterance end (`[EV-103]`). Modern detectors face a hard precision-recall-latency wall: `OpenAI Server VAD` (`282 ms` EOT, **`45.8–52.5%` FPR**), `VAP` (`368 ms` EOT, `0.055` FPR, `994 ms` INT), `Semantic VAD` (`793 ms`, `0.018` FPR, **`0.303` recall**), `SmartTurn v3` (`1,017 ms`, `0.047` FPR, **`0.107` INT recall**) (`[EV-104, EV-105, EV-106]`).
- *Talking Turns* (`S-719`, `[EV-729]`, **v2 full-HTML**): Speaker-turn gaps occupy **`32.5%`** of cumulative duration (cascaded) vs **`13.2%`** (GPT-4o) vs **`11.8%`** (Moshi).
- Do **not** blindly inject verbal fillers: `Ultravox v0.7` (`88.0%` filler rate) achieves `3.88 s` first-word time yet causes **`47.9%` interruptions** and inflates total task time to `8.40 s` (`[EV-115]`).
- Cold-start serverless containers add `1,200–2,000 ms` on Turn 1 (`[EV-424]` *v1 `[ASSUMPTION]`*); Render's free tier sleeps after `15 min` idle (`~1 min` wake; `[EV-332]` *v1 `[ASSUMPTION]`*). **Always-on Fly.io** (`shared-cpu-1x` 256MB, `$2.19/mo` list / **`$0` net on Free plan `$5/mo` credit (`S-609`)**, `min_machines_running = 1`, 30s WS heartbeat `S-620`, region **`iad` or `sin` — NOT `bom` `S-617`**) avoids cold-call failures.

### 2.2 Twilio Stack Capabilities, Bilingual Code-Switching & Audio Immersion
- **ConversationRelay** (`$0.07/min` add-on + `$0.0085/min` US local inbound = **`$0.0785/min`**; `[EV-231, EV-232]`) natively provides: Deepgram `nova-3-general` `multi` + `en-IN` (`mCQMfsqGDT6IDkEKR20a`) + `hi-IN` (`IvLWq57RKibBrqZGpQrC`) (`[EV-224, EV-227]`), ElevenLabs **`-v4`** inline acting tags (`[whispering]`, `[sighs]`, `[gasp]`, `[slow, low voice]`, `~100 ms` `[VENDOR-REPORTED]`; `[EV-225]`), semantics-aware ML `turnDetection` (`turnMinSilence=300 ms`, `eotThreshold=0.8`, `speechTimeout=2000 ms`; `[EV-219]`), `ignoreBackchannel`, `echoPromptFiltering` (`[EV-218, EV-223]`), `applicationReconnect="true"` (500 buffered events / 10 s, max 5 reconnects; `[EV-216]`), native `dtmfDetection`, and `<Failover>` (`[EV-222]`). **Limitation**: `play` documents no multi-track background mixing or audio-ducking parameter (`[EV-215]`).
- **Twilio Agent Connect (`twilio-agent-connect-python`, MIT, Python 3.11+)** provides `TACFastAPIServer` and `ConversationRelay-Only Mode` plus OpenAI GPT-Live/Realtime extras (`[EV-206, EV-207, EV-208, EV-212]`), **but** has no built-in Gemini Live extra in core README (`[EV-211]`), ships telemetry enabled by default (`TAC_ANALYTICS_DISABLED=true`; `[EV-210]`), is not PCI compliant (`[EV-209]`), and adds managed billing if Conversation Memory/Orchestrator are enabled (`$0.005`/daily profile, `$0.0028`/1K gen chars, `$0.007`/recall; `[EV-233]`).
- **Media Streams** (`$0.0044/min` add-on + `$0.0085/min` US local inbound = **`$0.0129/min`**; `[EV-231, EV-232]`) streams raw bidirectional `audio/x-mulaw` 8 kHz base64 JSON (`[EV-229]`), enabling custom **ambient Noir rain/tape-hiss mixing, ducking, and phone-line DSP**, plus pluggable STT/TTS (e.g., Sarvam AI, Deepgram, ElevenLabs) via Python **Pipecat (BSD 2-Clause, `S-616`)** — at the cost of DIY barge-in/VAD, `8→16 kHz` resampling for Sarvam (`S-618`), and explicit `clear` event queue flushing (`[EV-303]` *v1 `[ASSUMPTION]`*).
- **Elastic SIP Trunking** (`$0.0045/min` US origination; `[EV-234]`) saves `$0.0084/min` over Media Streams while adding heavy SIP/NAT/TLS ops overhead.
- **Avoid India Toll-Free**: **`$20.00/mo + $0.3041/min`** inbound (`[EV-235]`) instantly wipes out the `$25` promo credit; use a **US Local Number (`$1.15/mo`)** (`[EV-231]`).

### 2.3 Hindi / English / Hinglish Speech Quality & Script Hazards
- **Named Entities Break Generic Hindi ASR**: On `LAHAJA` (12.5 hr, 132 speakers, 16 kHz PCM), `Google Chirp` scores **`63.2%` WER** on named entities (`N1`) vs `IndicASR M3` **`24.4%`** (`14.3%` overall vs OpenAI WhisperV3 `32.4%`; `[EV-123, EV-124]`). Implication: never require exact ASR spelling for clue keywords — use **Devanagari Unicode canonicalization (`[EV-128]`) + phonetic/fuzzy matching + DTMF keypad backup (`[EV-214, EV-426]`)**.
- **Hinglish Code-Switching & Script Variance**: `DASHA` (`arXiv:2603.06373`, `DISPLACE-M` 1st/25) shows even `IndicConformer-600M-Multi` starts at **`26.78% tcpWER`**; Unicode canonicalization drops `Qwen3-ASR-1.7B` from `19.61% → 19.27%`, and contextual LLM error correction hits `18.59%` (`[EV-127, EV-128]`). Intra-sentence language confusion and accent bias drive CS-ASR errors (`[EV-129]` *abstract only*).
- **TTS Intelligibility vs Native Accent**: On `PSP v1` (`n=20` Hindi wavs), retroflex/aspiration collapse is `0.0%` for `Sarvam Bulbul`, `ElevenLabs v3`, and `Cartesia Sonic-3` (`4.5%` RR for Indic Parler-TTS), yet **`FAD` reverses `WER`**: `Sarvam Bulbul` (`211.8`) < `ElevenLabs v3` (`227.5`, `0.006` WER) < `Indic Parler-TTS` (`248.4`) < `Cartesia Sonic-3` (`267.4`, `0.025` WER) (`[EV-125, EV-126]`). Crucially, `LLM-WER` rewards Americanized English inside Hinglish — **run a blind native-ear A/B bake-off**.
- **Sarvam Streaming Format Requirements (v2, `S-618`, `S-619`)**: `Saaras V4` streaming expects **`16 kHz` PCM/WAV** (resample Twilio 8 kHz μ-law!), and `Bulbul V4 Flash` (`₹2.00/1k`) requires native Devanagari+Latin script.
- **ElevenLabs v3/v4 Drops SSML**: Modern ConversationRelay ElevenLabs models ignore SSML `<break>`/`<prosody>` and require inline audio tags (`[EV-225, EV-309, EV-316, EV-615]`). *(Internal latency drift noted between `S-605` `~75ms` Flash vs `S-606` `~100ms†`.)*

### 2.4 Security, Compliance (US + India), Leakage Theory & Replayable Noir Design
- **Webhook & WebSocket Security**: Validate `X-Twilio-Signature` (HMAC-SHA1/SHA256) on HTTP `/twiml` webhooks using exact `PUBLIC_BASE_URL` (avoiding proxy TLS/slash mismatch) **AND** on the ConversationRelay WS handshake (`S-715`, `EV-708`, **v2** — Shared Keys `HMAC-SHA256` optional for HTTP only, `S-703`), plus mandatory Console **Predictive & Generative AI/ML Features Addendum** (`EV-709`). Bind WebSocket connections with a **single-use signed JWT/nonce passed via `<Parameter>`** (`setup.customParameters`, `EV-712`), `wss://` TLS, per-caller rate limits, 4-min hard duration cap, global concurrency cap (`15–20`), and Twilio `DialingPermissions` / Geo Permissions locked (`S-720`, `[EV-401–403, 405, 408, 701–708, 713]`).
- **Low-Latency Streaming Guardrails & Dual Leakage Guarantee (v2 Track E)**: Secondary LLM-judge guardrails add `200–500 ms`; use `<20 ms` invisible-Unicode stripping (`EV-516, 517`) + Devanagari `NFC` + Python state-gated **positive-only** context isolation (**delete `forbidden_topics[]`!** `EV-513–515`) + `<2 ms` `< > &` / untrusted-tag sanitizer (`[EV-407, EV-410]`) + exact-canary **`CRITICAL_PROMPT_BUG` serialization tripwire** emitting a uniform static clip (NOT a semantic shield or differential confirmation oracle! `EV-501, 504, 510, 524`).
- **US & India Compliance (Updated v2 Primary Texts)**: Keep MVP **100% inbound PSTN**.
  - **FCC `24-17`** (`S-714` PDF, adopted Feb 2 / released Feb 8, 2024): bars outbound AI voices w/o consent; **no express inbound safe-harbor sentence** — inbound exclusion rests on `"make"`/`"initiate"` under 47 U.S.C. § 227(b)(1)(A). *(`[v1 Baseline]` cited snippets `EV-411, EV-412`.)*
  - **Colorado `SB26-189`** (`S-713`, signed May 14, 2026, eff. Jan 1, 2027): **repeals & reenacts `SB24-205`**, narrowing to consequential-decision ADMT (**excludes** free mystery game!). *(`[v1 Baseline]` cited CO AI Act `EV-414`.)*
  - **CA `BPC § 17941` (SB 1001)** (`S-708`): covers `"online"` commercial/electoral bots — keep brief `3–4 s` upfront AI disclosure as safe harbor + transparency (`[EV-413, EV-414]`).
  - **A2P 10DLC / TRAI SMS**: Defer outbound clue SMS — US A2P 10DLC costs **`$4` brand + `$15` vetting + `$2/mo` Sole Prop (`$19` upfront)** / **`$44 + $15 + $1.50–$10/mo` Standard (`$59` upfront)**, `"<1 wk"` (`S-710`; *`[v1 Baseline]` estimated `~$20–25` upfront + `5–7` business days, `EV-420, EV-421`*); India TRAI TCCCPR 2025/DLT mandates 140/160 series (`EV-418, EV-419` — blocked SSL `G-005`).
  - **Privacy**: **Raw audio recording OFF** (CIPA two-party consent; `[EV-415]`), HMAC-hashed `From`, bilingual erasure (`*0` / `"delete my file"` / `"meri file mita do"`), and retention policy mindful of India **DPDP Rules 2025 Rule 8** (Third Schedule dormancy erasure w/ 48h notice; Seventh Schedule 1-yr log floor if applicable; `[EV-416, EV-417]` — PDF blocked 403 `G-005`).
- **Differentiation vs *Dial-a-Mystery*** (`[EV-428]`): Combine 10-second cold open (zero IVR/hold music), **Hinglish emotional code-switching as a gameplay tell**, DTMF keypad vault puzzles, diegetic static/relay latency masking, HMAC-keyed returning-caller memory with cliffhangers, and `*0` reset so judges can replay Call #1 and Call #2 cleanly (`[EV-426, EV-427, EV-429, EV-432]`).

---

## 3. Source Quality & Provenance Summary

*Full `228`-record combined catalog (161 active v2 + 67 superseded v1) resides in [evidence_ledger.jsonl](evidence_ledger.jsonl). Key representative primary sources across Tracks A/B/E/F/G + notable legacy C/D:*

| Source ID | Author / Org & Year | Channel & Tier | Garousi Score | Vendor-Reported? | Key Verified Contribution |
| :--- | :--- | :--- | :---: | :---: | :--- |
| `S-101` | Stivers et al. (2009), *PNAS* | White (Peer-Reviewed, FT) | N/A | No | `+208 ms` cross-linguistic turn gap (`EV-101`) |
| `S-102` | Levinson & Torreira (2015), *Frontiers* | White (Peer-Reviewed, FT) | N/A | No | `~200 ms` gap vs `>600 ms` planning paradox (`EV-102`) |
| `S-103` | Lin et al. (2025), *Full-Duplex-Bench v1* | GL-1 (arXiv FT) | 0.90 | No | Moshi `98.9–100%` pause takeover vs Freeze-Omni (`EV-108, EV-109`) |
| `S-104` | Lin et al. (2026), *Full-Duplex-Bench v3* | GL-1 (arXiv FT) | 0.95 | No | Gemini Live 3.1 `22%`/`46.7%` silent bug, Ultravox `88%` filler (`EV-111`–`EV-115`) |
| `S-107` | Shiomi et al. (2025), *ProvSec 2025* | White (Peer-Reviewed, FT) | N/A | No | `3/30 (10%)` single-turn NPC secret leakage (`EV-117`) |
| `S-111` | Sesame Team (2026), *TurnBench* | GL-1 (arXiv FT) | 0.90 | No | `−151 ms` human overlap & Table IV EOT/INT latencies (`EV-103`–`EV-106`) |
| `S-115` | AI4Bharat (2024), *LAHAJA* | GL-1 (arXiv FT) | 0.90 | No | Named entities: Chirp `63.2%` vs IndicASR M3 `24.4%` (`EV-123, EV-124`) |
| `S-116` | *PSP v1* (2026), Indic TTS Audit | GL-1 (arXiv FT) | 0.85 | No | Hindi `FAD` vs `WER` reversal (`n=20` pilot; `EV-125, EV-126`) |
| `S-118` | *DASHA* (2026), DISPLACE-M 1st/25 | GL-1 (arXiv FT) | 0.90 | No | Hinglish `tcpWER` `26.78% → 18.59%`, Unicode norm (`EV-127, EV-128`) |
| `S-202`/`S-203`/`S-217`–`S-221` | Twilio Official Docs (Oct–Dec 2026) | GL-1 (Official Docs, FT) | 0.85 | Yes `[VENDOR]` | ConversationRelay protocol, `hi-IN`/`en-IN`/`multi`, `-v4`, `applicationReconnect` |
| `S-207`/`S-209`/`S-210`/`S-222` | Twilio Official Pricing (Dec 2026) | GL-1 (Official Pricing, FT) | 0.80 | Yes `[VENDOR]` | `$0.07` CR, `$0.0044` MS, `$0.0085` US, `$0.3041+$20` India TF |
| `S-214`/`S-224` | Twilio Agent Connect GitHub/Docs (2026) | GL-1 (Official Repo, FT) | 0.80 | Yes `[VENDOR]` | MIT Python 3.11+ SDK, relay-only mode, no Gemini Live extra |
| `S-225` | Deepgram Multilingual Docs (2026) | GL-1 (Official Docs, FT) | 0.80 | Yes `[VENDOR]` | Nova-3 `multi` 55 langs, `endpointing=100 ms` (`EV-227`) |
| `S-212`/`S-213` | Devpost Twilio Voice AI Hackathon | GL-1 (403 snippet) | 0.70 | Yes `[1st-party]` | Deadline Jan 25, 2027, `$30K` pool (`[UNVERIFIED — G-001]`) |
| `S-301`–`S-325` | *v1 Legacy*: OSS/Pricing/Cloud/DB (`Sarvam`, `EL`, `Fly`, `Neon`, `OpenAI`, `Cartesia`) | GL-1/GL-2 (snippets) | 0.60–0.85 | Mixed | `[SUPERSEDED by S-601–S-620]` TCO inputs, hosting WS limits |
| `S-401`–`S-425` | *v1 Legacy*: OWASP, FCC 24-17, DPDP/TRAI, Benchmarks, ARGs | GL-1/GL-2/GL-3* (snippets) | 0.55–0.85 | No | `[SUPERSEDED by S-701–S-720]` (`S-404`/`S-421` GL-3 non-load-bearing) |
| `S-501`–`S-515` | **v2 Track E**: 15 Full-Text arXiv Papers (`Gandalf`, `Tensor Trust`, `AIDG`, Pink Elephant, Hinglish) | GL-1 (arXiv HTML FT) | 0.85–0.95 | No | Inferential/paraphrase leaks, sycophancy `17.7→86.2%`, `7.75×` oracle, `8.3×` Hinglish bypass, Clopper-Pearson (`EV-501`–`EV-525`) |
| `S-601`–`S-620` | **v2 Track F**: Official Pricing/Docs (OpenAI, Deepgram, Sarvam, EL, Cartesia, Gemini, Fly.io, Cloud Run, Neon, Pipecat) | GL-1 (Official FT, 33/35) | 0.85–0.95 | Yes `[VENDOR]` | `gpt-6-luna`, DG promo `$0.0058` + `$200`, Fly Free `$5/mo` & no `bom`, `Saaras V4` 16 kHz, `EL v4 Turbo`, Pipecat BSD-2 (`EV-601`–`EV-635`) |
| `S-701`–`S-720` | **v2 Track G**: Twilio WS/Shared Keys/Geo/A2P, OWASP, `FCC-24-17A1.pdf`, `CA BPC § 17941`, `CO SB26-189`, `Talking Turns` | GL-1 (Official/PDF/HTML FT, 30/31) | 0.85–0.95 | Mixed | `CO SB26-189` repealed `SB24-205`, FCC PDF, CR WS `X-Twilio-Signature`, A2P `$19/$59`, `Talking Turns` `32.5%` gap (`EV-701`–`EV-731`) |

*\*`0` GL sources scoring `< 0.50` retained; `0` retractions found in Crossref/OpenAlex.*

---

## 4. Contradiction & Uncertainty Map (Summary)

Full reconciled table (`C-001`–`C-010` + legacy `C-011`) resides in [knowledge_base/contradictions.md](knowledge_base/contradictions.md). Key shifts from v1 to v2:
- `C-001` (Budget vs DX): Media Streams + Pipecat (BSD 2-Clause) delivers `712–1,305 min/mo` (`2.3×–4.3×` CR's `303 min` cap).
- `C-002` (Vendor vs Independent): `Talking Turns` (`32.5%` cascaded gap vs `13.2%` GPT-4o / `11.8%` Moshi) added alongside `TurnBench` `368–1,017 ms` EOT.
- `C-003` (S2S Paradox): Updated with `gemini-live-duplex-1` `$0.09/min` (`197–222 min`) and `gemini-live-1` `$0.023/min` floor.
- `C-005` (API Drift): Expanded with `gpt-6-luna`, Fly.io `bom` removed (`iad`/`sin` active), Sarvam `Saaras V4` 16 kHz PCM, EL `S-605` vs `S-606` latency drift.
- `C-007` (v2): Exact-String Non-Exposure vs Semantic Leakage (`F-3` fix — Dual Guarantee replacing `"0% leak"`).
- `C-011` (Legacy v1 `C-007`): Evidence Asymmetry (16 kHz `LAHAJA` vs zero 8 kHz μ-law PSTN Hinglish academic benchmarks).
- `C-008` (Legal): Updated with `CO SB26-189` repealing `SB24-205` & `FCC 24-17` PDF `"make"`/`"initiate"` wording.
- `C-010` (Free Tier vs Cold Start): Updated with Fly.io Free Plan (`$5/mo` usage credit w/ card).

---

## 5. PRISMA-Style Search & Screening Funnel (v1 Baseline → v2 Remediated)

| Stage | v1 (Snippet-Heavy) | **v2 (Primary-Verified)** | Breakdown / Notes |
| :--- | :---: | :---: | :--- |
| Search queries executed | **80** | **80 + E/F/G rounds** | v1: Track A (15), B (28), C (18), D (14), Gate 2 Repair (5) *(variance vs 50 soft cap logged as `D-1`)*; v2 added primary-fetch rounds for Tracks E/F/G |
| Candidate records identified | **~190+** | **~245+** | Academic (~73+), Twilio/provider docs (~75+), OSS/cloud/pricing (~42+), Security/legal/ARG (~55+) |
| Curated unique sources in `sources/` | **94** | **98 active (160 files)** | `S-101`–`S-122` (+4 HTML), `S-201`–`S-225` (excl. 3 404s), `S-301`–`S-325` (retired), `S-401`–`S-425` (retired), `S-501`–`S-515` (15), `S-601`–`S-620` (20), `S-701`–`S-720` (20) |
| Full-text sanitized & SHA-256 verified claims | `52 / 137` (`38.0%`) | **`140 / 161` (`87.0%`)** | Track A: 20, B: 32, E: 25, F: 33, G: 30 (`0` SHA mismatches, `0` retractions, `0` IPI leaks) |
| Ephemeral `vertexaisearch` redirects | `49 / 50` C/D (`13` 404s) | **`0`** | Retired to `superseded_snippet_ledger_v1.jsonl` |
| Downgraded / non-full-text claims | `85 / 137` | **`21 / 161`** | `13` Track A arXiv abstracts (`4` have HTML companions), `5` Devpost HTTP 403 (`G-001`), `2` Track F honest omissions (`EV-601`, `EV-620`), `1` Track G arXiv abstract (`EV-730`) |
| Excluded during screening | **~96+** | **~96+** | 4 stale 404 Twilio paths, uncorroborated `Haiku 5.5`, duplicate/derivative blogs, off-scope languages |

---

## 6. Stopping & Gap Report

- **Stopping Criteria Met**: **Coverage** (all 5 STORM lenses + every option-matrix cell covered) + **Source Diversity** (`>= 2` independent sources per load-bearing ADR) + **Budget Backstop** (capped after 1 bounded repair pass + E/F/G remediation; `D-1` logged).
- **Open Gaps & Closure Actions (`G-001`–`G-007` + Legacy `v1 G-006`)**: Full matrix in [knowledge_base/index.md](knowledge_base/index.md) and bound directly to Sprint-0 tasks `TASK-001`–`TASK-005` in [05_implementation_plan_rtm.md](05_implementation_plan_rtm.md).

