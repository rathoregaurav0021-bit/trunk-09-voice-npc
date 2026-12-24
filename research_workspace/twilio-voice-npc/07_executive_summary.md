# Executive Summary: *TRUNK 09* — Production-Standard Voice-First NPC Blueprint (Merged v1 + v2)

> **Merge Notice (Zero Information Loss)**: Combines the complete **v1 workflow summary, concept differentiators, stack breakdown, and open-gap descriptions** (`research_workspace(2)`) with **v2 remediated loophole fixes (`F-3`), all 10 primary-source factual corrections, and updated verification counts** (`research_workspace(1)`).

## Process Deviations
- **`D-1` (Stage 2 Soft Search Budget Variance)**: `00_research_brief.md` set a soft cap of `<= 50` searches across 4 delegated workers; initial v1 discovery used **75 searches** (+5 bounded Gate 2 repair searches = 80 total) because Track B encountered 4 relocated Twilio doc URLs and Track C drilled into exact cloud/LLM/STT/TTS pricing. Track E/F/G primary-source remediation rounds ran subsequently. *Quality lost*: None — expanded retrieval raised full-text SHA-256 verification from **`38.0%` (`52/137`) → `87.0%` (`140/161`)**. Logged transparently in [execution_log.md](execution_log.md).

## Workflow Completion & Verification Status
- **Stages Completed (v1 + v2)**: Stage 1 (Gate 1 Brief), Stage 2 (4 parallel v1 workers `W-A`–`W-D` + 3 primary-verified v2 remediation workers `W-E`–`W-G`), Stage 3 (Merged ledgers: `137` v1 claims archived, `161` active v2 claims, **`228` unified master ledger claims**; 10 active conflicts + 1 legacy conflict preserved), Stage 4 (Stopping & Gap Report), Stage 5 (**Isolated Gate 2 Verifier v1** `ea73e0a7-6470-4db9-99b9-33e0967af5af` + bounded repair pass + **fresh Isolated Gate 2 Verifier v2** `66fde9af-a351-43bb-a055-3edf88334539`), Stage 6 (All 5 Tier-2 specs + Executive Summary, now merged with zero loss).
- **Stages Skipped / Failed**: None (`0` skipped; `0` unresolved blocking findings — `F-1`, `F-2`, and `F-3` all resolved).
- **Loophole Remediation Completed (`F-3` Resolved)**:
  1. **Loophole #1 Fixed (Unverified / Snippet / 404 Claims)**: Retired the old snippet-only Track C/D ledger to [knowledge_base/superseded_snippet_ledger_v1.jsonl](knowledge_base/superseded_snippet_ledger_v1.jsonl) (and retained all 67 unique Track C/D records inside the merged [evidence_ledger.jsonl](evidence_ledger.jsonl) tagged `superseded_v1`), replacing them with **3 primary-verified tracks (`W-E`, `W-F`, `W-G`)** fetching official docs, statutes, `FCC-24-17A1.pdf`, and arXiv HTML papers. Active ledger jumped from **`52/137` (`38.0%`) → `140/161` (`87.0%`) full-text SHA-256 verified** with **`0` `vertexaisearch` redirects**, **`0` retractions**, and **`0` IPI leaks**.
  2. **Loophole #2 Fixed (`"0% Leak"` Contradiction)**: Completely removed `"0% spoiler leak"`, deleted `forbidden_topics[]` (Pink Elephant priming!), reframed the canary check strictly as a **`CRITICAL_PROMPT_BUG` serialization tripwire** (not a semantic shield), and introduced a scientifically honest **two-part guarantee**: **(a) Structural Non-Exposure** (`0` locked literals + `0` negative-constraint entity names in all 14 FSM serialized payloads) + **(b) Bounded Empirical Semantic Containment** (`TEST-004` v2, `n=100` multi-turn Hinglish/sycophancy/confirmation suite → exact Clopper-Pearson 95% upper bound **`<= 2.95%` 1-sided / `<= 3.62%` 2-sided** at `k=0`, replacing invalid v1 `0/30 = 0%`).
- **Stage 5 Verification Independence**: **Independent** (`isolated_subagent` v1 `ea73e0a7-6470-4db9-99b9-33e0967af5af` + **fresh `isolated_subagent` v2** `66fde9af-a351-43bb-a055-3edf88334539`). Verdict on remediated Tracks **E/F/G**: **`PASS_WITH_DOWNGRADES`** (`0` real `MAJOR`, `0` SHA/quote errors, `100%` Clopper-Pearson & TCO math verified). Legacy `EV-1xx`/`EV-2xx` quote-format/schema items (`14` enum, `18` markdown pipe formatting) and external blocks (`Devpost 403`, `DPDP/TRAI 403/SSL`) remain transparently logged.

---

## Key Factual Corrections Caught by v2 Primary Verification
1. **Fly.io Mumbai (`bom`) is GONE** (`S-617`) → deploy in **`iad`** (US Twilio edge) or **`sin`** (Singapore).
2. **Fly.io Free Plan NOW exists** (`S-609`, `$5/mo` usage credit w/ card) — eliminates `$2.19/mo` compute deduction.
3. **Deepgram Nova-3 `multi` promo** (`S-603`) is **`$0.0058/min`** (37% cheaper than `$0.0092`) + **`$200` free credit**.
4. **OpenAI `gpt-6-luna`** (`S-602`, `$0.10/$0.50/$0.01`) is 4× cheaper than `gpt-4.1-mini` (`$0.40/$1.60/$0.10`).
5. **ElevenLabs `v4 Turbo`** (`S-605`, `$0.04/1k`, 90+ langs, audio tags) is live *(internal latency drift: `S-605` `~75ms` Flash vs `S-606` `~100ms†`)*.
6. **Sarvam `Saaras V4`** streaming expects **`16 kHz` PCM/WAV** (`S-618` — resample from Twilio 8 kHz μ-law!), and `Bulbul V4 Flash` (`₹2.00/1k`) needs native Devanagari+Latin script (`S-619`).
7. **Plain `gemini-2.5-flash` absent** from pricing (`S-608`); `gemini-live-duplex-1` = flat `$0.09/min` (`197–222 min` cap).
8. **Colorado `SB26-189`** (`S-713`, signed May 14, 2026, eff. Jan 1, 2027) **repealed & reenacted `SB24-205`**, narrowing to consequential-decision ADMT (excludes free mystery NPC!).
9. **FCC `24-17`** (`S-714` PDF) has no express inbound safe-harbor quote (inbound exclusion rests on `"make"`/`"initiate"`).
10. **Twilio ConversationRelay WS handshake** (`S-715`) confirms **`X-Twilio-Signature` IS sent** + requires accepting the **Predictive & Generative AI/ML Features Addendum** in Console.

---

## Recommended Concept & Architecture (v2 Active)

### Flagship Concept: ***TRUNK 09 — The Midnight Lost-and-Found Exchange* (*Raat ka Exchange*)**
An original, non-copyrighted 1994 rain-soaked railway switchboard Noir mystery starring **Operator Meera Sen** (`Case File #047`). **Why it beats generic AI phone mysteries**:
1. **Diegetic Telephone Fit**: Zero menus, zero hold music — a switchboard operator belongs on a live phone call (rain ambience, rotary clicks, DTMF vault codes).
2. **Bilingual Code-Switching as a Gameplay Mechanic**: Formal Indian English (`en-IN`) when guarded → natural rapid **Hindi/Hinglish** when rattled or trusting you.
3. **Replayability Built for Judges**: 3-call episodic arc remembered via `HMAC-SHA256(pepper, From)` + instant `*0` reset so a judge can experience Call #1 and Call #2 back-to-back.

### Primary Stack (`ADR-001`–`ADR-005`)
- **Primary Transport (`ADR-001`)**: **Twilio Media Streams (`<Connect><Stream>`, `$0.0129/min`, `~1,848` TW min) + Pipecat (BSD 2-Clause, `S-616`)** behind a thin `VoiceTransportAdapter`. **Fallback Adapter**: **ConversationRelay Direct** (`$0.0785/min`, `~303 min` cap, ElevenLabs `-v4` acting tags + Twilio ML turn detection) — switchable via one env var if Sprint-0 DIY barge-in misses threshold.
- **Voice & LLM Pipeline (`ADR-002`)**: Cascaded streaming — **Sarvam `Saaras V4` (8→16 kHz resampled) + `Bulbul V4 Flash` (`1,004–1,305 min/mo`)** *or* **Deepgram `Nova-3` promo (`$200` credit) + ElevenLabs `v4 Turbo` (`712–800 min/mo`)** + **`gpt-4.1-mini` / `gpt-6-luna`**. *(v1 baseline estimates were `~$0.0309/min` = `~990 min/mo` Sarvam / `~$0.0413/min` = `~627 min/mo` DG+EL.)* Rejects pure S2S (`Gemini Live`) as P0 due to `22%` (`46.7%` hard) silent tool-call turns, preview EOL, and `$0.09/min` duplex cost.
- **Security & State (`ADR-003`–`ADR-005`)**: Deterministic Python `MysteryStateMachine` with **Structural Non-Exposure** (`0` locked literals + **zero `forbidden_topics[]`**) + **`n=100` Bounded Empirical Semantic Containment** + `CRITICAL_PROMPT_BUG` canary tripwire, `NFC` Devanagari canonicalization + fuzzy match + DTMF vault backup (`4912#`), always-on **Fly.io (`iad` or `sin`, `$0`–`$2.19/mo`, `min_machines_running = 1`, 30 s WS ping)**, **Neon Postgres Free** (warmed at WS `start`), **100% inbound US Local Number (`$1.15/mo`)** (zero outbound dialing via `DialingPermissions`, zero A2P 10DLC / India DLT SMS, zero raw audio/PII, 3–4 s AI disclosure, `*0` / bilingual erasure, `15`-call & `$1.50/day` circuit breakers).

## Top 3 Trade-Offs
1. **Runway + Noir Ambience vs Turn-Taking Effort (`ADR-001`)**: Media Streams delivers `2.3×–4.3×` combined runway (`712–1,305` vs `303 min`; `6×` on Twilio bucket alone) and continuous rain mixing, *but* adds ~3–4 days of DIY barge-in/VAD, `8→16 kHz` resampling, & `clear`-flush engineering vs ConversationRelay Direct's turnkey ML turn detection.
2. **Positive-Only FSM & Eval Rigor vs Freeform Improvisation (`ADR-003`)**: Excluding locked clues *and* `forbidden_topics[]` from LLM context plus running an `n=100` multi-turn Hinglish eval provides scientifically honest containment, *but* requires authoring a 14-node scene graph and careful beat phrasing so Meera feels alive, not scripted.
3. **US Local Number Cost vs India Dialing Convenience (`ADR-005`)**: A `$1.15/mo` US local number (`$0.0085/min`) avoids India toll-free (`$20/mo + $0.3041/min`) and A2P/DLT SMS traps, *but* means India-based callers incur international PSTN rates unless an optional P2 WebRTC test dialer is added.

## Key Open Evidence Gaps (`G-001`–`G-007` + Legacy `v1 G-006`)
- **`G-001`**: Devpost `/rules` Cloudflare HTTP 403 → manual browser check (`TASK-001`).
- **`G-002`**: No academic 8 kHz μ-law PSTN Hinglish WER/backchannel benchmark → live 20-utterance bake-off (`TASK-003`).
- **`G-003`**: ConversationRelay `$0.07/min` ElevenLabs bundling ambiguity → Day-1 2-min Console billing test (`TASK-002`).
- **`G-004`**: Sarvam `Saaras V4` `16 kHz` resampling, diarization (`₹0.59`), FX rate, international billing & `iad` vs `sin` RTT → Sprint-0 spike (`TASK-003`, `TASK-004`).
- **`G-005`**: India DPDP Rules 2025 `G.S.R. 846(E)` (`403`) & TRAI TCCCPR 2025 (`SSL`) → manual Gazette PDF check (`TASK-005`).
- **`G-006` (v2)**: Live `wss://` `RequestValidator`, `S-605` vs `S-606` ElevenLabs latency drift, Neon wake latency, Cartesia Hindi/latency, Pipecat SmartTurn → Sprint-0 empirical tests (`TASK-002`–`TASK-004`, `TEST-006`).
- **`G-007`**: India PSTN dialing cost into US `+1` number → optional P2 browser WebRTC test dialer (`TASK-018`).
- **`G-008` (Legacy `v1 G-006`)**: Anthropic Haiku / active `gpt-realtime` model IDs & CA SB 243 → excluded from P0 scope; re-check only if scope changes.

## Saved Unified Specification Suite (`research_workspace/twilio-voice-npc/`)
- [00_research_brief.md](00_research_brief.md) — Locked Gate 1 Brief & STORM Map
- [01_evidence_synthesis_mlr.md](01_evidence_synthesis_mlr.md) — Merged Multivocal Synthesis, PRISMA Funnel & Gap Report
- [02_solution_options_adrs.md](02_solution_options_adrs.md) — Concept Matrix, Pugh + v1/v2 TCO Tables & MADR v4.0 ADRs (`ADR-001`–`ADR-005`)
- [03_prd_ears_spec.md](03_prd_ears_spec.md) — Merged EARS PRD (`REQ-001`–`REQ-018`), User Stories & PR/FAQ
- [04_technical_design_rfc.md](04_technical_design_rfc.md) — Complete Architecture, Contracts, DDL, Story Graph, Latency, Failure Modes & Rollout
- [05_implementation_plan_rtm.md](05_implementation_plan_rtm.md) — 33-Day Build Plan (`TASK-001`–`TASK-021`) & Bidirectional RTM (`TEST-001`–`TEST-012`)
- [07_executive_summary.md](07_executive_summary.md) — Merged Executive Summary
- [verification_report.md](verification_report.md) — Isolated Gate 2 Audit v1 & Repair Sign-Off
- [verification_report_v2.md](verification_report_v2.md) — Isolated Gate 2 Audit v2 (Tracks E/F/G Sign-Off)
- [evidence_ledger.jsonl](evidence_ledger.jsonl) — Unified **`228`-record** Master Ledger (`161` active v2 + `67` superseded v1 + `v1_previous_values` on `38` updated claims)
- [execution_log.md](execution_log.md) — Complete Event Log (v1 + v2)
- [knowledge_base/index.md](knowledge_base/index.md) | [knowledge_base/contradictions.md](knowledge_base/contradictions.md)
- Track Reports: [track_A.md](knowledge_base/track_A.md) | [track_B.md](knowledge_base/track_B.md) | [track_C.md](knowledge_base/track_C.md) *(retired)* | [track_D.md](knowledge_base/track_D.md) *(retired)* | [track_E_leakage.md](knowledge_base/track_E_leakage.md) | [track_F_primary_cost_transport.md](knowledge_base/track_F_primary_cost_transport.md) | [track_G_primary_security_legal.md](knowledge_base/track_G_primary_security_legal.md)
- Exact Ledger Snapshots: [superseded_snippet_ledger_v1.jsonl](knowledge_base/superseded_snippet_ledger_v1.jsonl) (`137` v1) | [evidence_ledger_v2_active.jsonl](knowledge_base/evidence_ledger_v2_active.jsonl) (`161` v2)

