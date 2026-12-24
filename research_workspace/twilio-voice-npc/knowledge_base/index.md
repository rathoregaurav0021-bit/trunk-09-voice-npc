# Knowledge Base Index, PRISMA Funnel & Stopping/Gap Report (Merged v1 + v2)

> **Merge Notice (Zero Information Loss)**: Combines the complete **v1 track table, tier distribution, PRISMA funnel, stopping criteria, and gap descriptions** (`research_workspace(2)`) with **v2 remediated Tracks E/F/G, verification jump metrics, and updated gaps** (`research_workspace(1)`). Because v2 reused `G-006`, the original v1 `G-006` (Haiku / `gpt-realtime` / CA SB 243) is preserved cleanly as **`G-008` (`Legacy v1 G-006`)**.

- **Problem Slug**: `twilio-voice-npc`
- **Date**: 2026-12-23
- **Active Tier**: Tier 2 (Standard Problem-to-Solution — Research & Build Plan Only)
- **Unified Master Ledger**: [../evidence_ledger.jsonl](../evidence_ledger.jsonl) — **`228` combined unique records** (`161` active v2 claims across `98` unique primary sources, **`140/161 = 87.0%` full-text SHA-256 verified**, **`0` `vertexaisearch` redirects**; plus `67` superseded v1 Track C/D claims preserved with `ledger_status: "superseded_v1"`, and `v1_previous_values` preserved on all `38` modified claims)
- **Exact Ledger Snapshots**:
  - Legacy v1 (137 claims): [superseded_snippet_ledger_v1.jsonl](superseded_snippet_ledger_v1.jsonl)
  - Active v2 (161 claims): [evidence_ledger_v2_active.jsonl](evidence_ledger_v2_active.jsonl)

---

## 1. Track Files (Active v2 + Retired v1 Retained for Audit History)

| Track File | Status | Domain Coverage | Sources | Claims | Full-Text Verified |
| :--- | :---: | :--- | :---: | :---: | :---: |
| [track_A.md](track_A.md) | Active | Psycholinguistic turn-taking, `TurnBench`, `FDB-v1/v2/v3`, Generative Agents, `ProvSec 2025`, `SCL`, `LAHAJA`, `PSP v1`, `DASHA`/`DISPLACE-M`, `PersonaGym` | 22 (`S-101`–`S-122` + 4 HTML) | 33 (`EV-101`–`EV-133`) | 20/33 (+4 HTML companions) |
| [track_B.md](track_B.md) | Active | Devpost hackathon rules, Twilio CR/TAC/MS/SIP docs, `hi-IN`/`en-IN`/`multi`, `-v4` tags, Dec 2026 pricing, Devpost 403 | 22 (`S-201`–`S-225`*) | 37 (`EV-201`–`EV-237`) | 32/37 (5 Devpost 403) |
| [track_C.md](track_C.md) | Retired (v1 history) | OSS/SDK issues, Pipecat/LiveKit/FastRTC, LLM/STT/TTS/S2S Hindi+English tables, two-bucket TCO models, Fly/Cloud Run/Render, Neon/Redis *(load-bearing claims superseded by `track_F`)* | 25 (`S-301`–`S-325`) | 35 (`EV-301`–`EV-335`) | 0/35 (snippets) |
| [track_D.md](track_D.md) | Retired (v1 history) | WS/Twilio security, OWASP LLM01/07, US FCC/CA/CO/CIPA & India DPDP/TRAI/DLT, A2P 10DLC, PSTN latency reality, ARG/Noir replayability *(load-bearing claims superseded by `track_G`)* | 25 (`S-401`–`S-425`) | 32 (`EV-401`–`EV-432`) | 0/32 (snippets) |
| [track_E_leakage.md](track_E_leakage.md) | **Active (v2)** | Inferential/hinting leaks, `Gandalf`, `Tensor Trust`, `AIDG`, Pink Elephant, Hinglish bypass, Clopper-Pearson | 15 (`S-501`–`S-515`) | 25 (`EV-501`–`EV-525`) | **25/25** (100% arXiv HTML) |
| [track_F_primary_cost_transport.md](track_F_primary_cost_transport.md) | **Active (v2)** | Official pricing/docs: OpenAI, Deepgram, Sarvam, ElevenLabs, Cartesia, Gemini, Fly.io, Cloud Run, Neon, Pipecat | 20 (`S-601`–`S-620`) | 35 (`EV-601`–`EV-635`) | **33/35** (2 honest omissions) |
| [track_G_primary_security_legal.md](track_G_primary_security_legal.md) | **Active (v2)** | Twilio WS/Shared Keys/Geo/A2P, OWASP LLM01/07, `FCC-24-17A1.pdf`, `CA BPC § 17941`, `CO SB26-189`, `Talking Turns` | 20 (`S-701`–`S-720`) | 31 (`EV-701`–`EV-731`) | **30/31** (1 arXiv abstract) |
| [contradictions.md](contradictions.md) | Active | 10 cross-track conflicts (`C-001`–`C-010`) + legacy `C-011` (`v1 C-007`) | — | — | — |

*\*Track B attempted 26 direct fetches; 3 stale 404 paths (`S-204`, `S-215`, `S-216`) were excluded from the 22 curated sources.*

### Source Tier & Quality Distribution (v1 Baseline Snapshot)
- **White (Peer-Reviewed / Formal)**: `3` claims (`S-101` PNAS, `S-102` Frontiers, `S-107` ProvSec 2025)
- **GL-1 (Official Docs / arXiv / Gov / Law Firms)**: `109` claims
- **GL-2 (Practitioner Benchmarks / GitHub Issues / Engineering Analyses)**: `23` claims
- **GL-3 (Discovery / Community Leads only — never sole ADR support)**: `2` claims (`S-404`/SO lead, demo reference)
- **Vendor-Reported Claims (`vendor_reported: true`)**: `66 / 137` in v1 (tagged `[VENDOR-REPORTED]`, counterbalanced by independent benchmarks in `C-002`, `C-003`, `C-006`)
- **Load-Bearing Claims (`is_load_bearing: true`)**: `103 / 137` in v1
- **Excluded GL `< 0.50`**: `0` retained in ledger (filtered during track curation)

---

## 2. Verification & PRISMA Funnel Summary (v1 → v2 Jump)

| Metric | v1 (Snippet-Heavy) | **v2 (Primary-Verified Remediation)** |
| :--- | :---: | :---: |
| Total `search_web` queries (v1 baseline) | **75** (A:15, B:28, C:18, D:14) + 5 repair = **80** | + E/F/G primary-source rounds *(variance vs 50 soft cap logged as `D-1`)* |
| Candidate records identified (incl. snowballing) | **~180–190+** (2 snowball sweeps around Stivers 2009, Park 2023, FDB) | **~245+** |
| Curated unique sources in `sources/` | `94` | **`98` active (`160` files on disk incl. retired C/D & 4 HTML companions)** |
| Total active claims | `137` | **`161`** (**`228`** unique in merged master ledger) |
| Full-text SHA-256 verified claims | `52 / 137` (**`38.0%`**) | **`140 / 161` (`87.0%`)** |
| Ephemeral `vertexaisearch` redirects | `49 / 50` C/D sources (`13` 404s) | **`0`** |
| Retracted studies | `0` | **`0`** |
| IPI / external image embeds | `0` | **`0`** |
| Unverified / downgraded remaining | `85` | **`21`** (`13` Track A arXiv abs, `5` Devpost 403, `2` F omissions, `1` G abs) |
| Records excluded during screening | **~86–96+** | Stale 404 Twilio paths (4), uncorroborated `Haiku 5.5` snippet (1), duplicate/derivative blogs, off-scope languages |

---

## 3. Stopping Criteria & Open Gaps (No Bypasses Attempted)

### 3.1 Stopping Rule Triggered
**Two substantive criteria + Hard Budget Backstop met simultaneously**:
1. **Coverage Met**: Every STORM persona question cluster in `00_research_brief.md` and every option-matrix cell (ConversationRelay Direct, TAC, Media Streams + Pipecat, Elastic SIP, Native S2S) has multi-source backing.
2. **Source Diversity Met**: All load-bearing architectural decisions rest on `>= 2` independent, non-derivative sources.
3. **Hard Budget Note**: Initial v1 searches reached **75** (+5 repair) vs the brief's **50-search** soft cap (`D-1`); subsequent v2 remediation closed `F-3` with targeted primary fetches (Tracks E/F/G).

### 3.2 Open Gaps & Honest External Blocks

| Gap ID | Blocked / Unverified Item | Impact / Detail | Closure Action |
| :--- | :--- | :--- | :--- |
| **`G-001`** | **Devpost `/rules`** (`S-212`, `S-213` — Cloudflare HTTP 403) | Exact prohibited-content, IP/AI-disclosure prose, `$25` promo expiry, WebRTC dialer rule unverified verbatim. | Manual browser check Day 1 (`TASK-001`). |
| **`G-002`** | **8 kHz G.711 μ-law PSTN Hinglish WER & backchannel FPR** | No academic benchmark isolates 8 kHz PSTN Hinglish voice-agent latency, `"mm-hmm"` false barge-in, or named-entity recall (`LAHAJA` is 16 kHz). | Live 20-utterance Twilio bake-off (`TASK-003`). |
| **`G-003`** | **ConversationRelay `$0.07/min` ElevenLabs bundling** (`C-004`) | `S-222`/`S-614`/`S-615` do not explicitly confirm whether ElevenLabs v4/Flash incurs `$0` surcharge or separate pass-through fees. | Day-1 2-min Console billing spike (`TASK-002`). |
| **`G-004`** | **Sarvam `Saaras V4` `16 kHz` resampling, diarization (`₹0.59`), FX rate, intl billing & `iad` vs `sin` RTT** | Affects US-East vs Singapore latency budget and real billed cost *(updated from v1 `iad` vs `bom` after `S-617`!)*. | Sprint-0 spike (`TASK-003`, `TASK-004`). |
| **`G-005`** | **India DPDP Rules 2025 `G.S.R. 846(E)`** (`meity`/`pib` HTTP 403) & **TRAI TCCCPR 2025** (`trai.gov.in` SSL error) | Primary Gazette PDFs blocked externally; v1 Track C/D snippet gaps closed by Tracks F/G (`S-601–720`). | Manual browser PDF inspection before commercial launch (`TASK-005`). |
| **`G-006`** *(v2)* | **Live `wss://` `RequestValidator`, `S-605` vs `S-606` EL latency drift, Neon wake time, Cartesia Hindi/latency, Pipecat SmartTurn** | Empirical runtime behavior & internal vendor latency discrepancy require measurement. | Sprint-0 empirical tests (`TASK-002`–`TASK-004`, `TEST-006`). |
| **`G-007`** | **India PSTN dialing cost into US `+1` number** | US local `+1` (`$1.15/mo`) saves `$25` Twilio credit vs India toll-free (`$20/mo + $0.3041/min`), but adds intl rates for India callers. | Optional P2 browser WebRTC test dialer (`TASK-018`, confirm under `G-001`). |
| **`G-008`** *(Legacy `v1 G-006`)* | **Anthropic Claude Haiku / active `gpt-realtime` model IDs & CA SB 243** | Uncorroborated `Haiku 5.5` excluded; companion-chatbot law CA SB 243 unsearched (low risk for bounded mystery game). | Exclude Haiku from P0 ADR; re-check only if scope changes. |

