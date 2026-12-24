# Track F: Primary-Source Verification — Cost Model, Voice Providers, Cloud Hosting & Transport

- **Problem Slug**: `twilio-voice-npc`
- **Track**: F (Loophole #1 Remediation — Official Primary Documentation Only)
- **Retrieved**: 2026-12-23
- **ID Block**: `S-601`–`S-620` (plus pre-archived `S-207`, `S-222`), `EV-601`–`EV-635`
- **Ledger**: [ledger_track_F.jsonl](file:///Users/gauravrathore/Downloads/research/research_workspace/twilio-voice-npc/knowledge_base/ledger_track_F.jsonl) (35 records; 33 `full_text_checked: true`, 2 `full_text_checked: false`; all 33 verified records byte-matched to `sources/S-6XX.md`)
- **Vendor Tagging**: All vendor-published pricing, latency, and capability statements are `[VENDOR-REPORTED]` (`vendor_reported: true`).

---

## 1. Executive Summary of Deltas vs `track_C.md`

Re-fetching 20 official primary pages via `sanitize_and_fetch.py` **invalidated or materially updated 8 assumptions** from the snippet-only `track_C.md`:

| Area | Old `track_C.md` Claim | Verified Dec 2026 Official Primary Fact | Source |
| :--- | :--- | :--- | :--- |
| **Fly.io Mumbai (`bom`)** | Deployed in `bom` Mumbai region | **`bom` is NOT in Fly.io's 17 active regions.** Nearest India region is **`sin` (Singapore)**; Twilio US-edge pairing is **`iad` (Ashburn, VA)**. | `S-617` (`EV-628`) |
| **Fly.io Free Tier** | "No free tier" (`$2.19/mo` hard cost) | **Free plan `$0/mo` includes `$5/mo` usage (with card)** on personal org (up to 3 non-performance Machines; auto-moves to Developer above `$5`). Effectively zeroes out `$2.19/mo` compute! | `S-609` (`EV-627`) |
| **Deepgram Nova-3 Multilingual** | `$0.0077–$0.0092/min` | **Promo PAYG `$0.0058/min` (was `$0.0092/min` list)** — **37% cheaper** than old upper bound, billed per second. Also **`$200` free credit** (no card, no expiry). | `S-603` (`EV-606`, `EV-607`) |
| **ElevenLabs TTS Lineup** | Only `Flash v2.5` (`$0.04/1k`, `~75ms`) & `v3` (`$0.08/1k`) | **NEW `v4` (`$0.08/1k`, 90+ langs, audio tags), `v4 Turbo` (`$0.04/1k`, `~100ms`, 90+ langs), and `v3 Conversational` (`$0.04/1k`).** Internal doc conflict: pricing page says `Flash ~75ms` / `v3 Conv ~280ms` vs models doc `~100ms†` / `~165ms†`. | `S-605`, `S-606` (`EV-615`–`EV-617`) |
| **OpenAI Low-Cost LLM** | `gpt-4o-mini` (`$0.15/$0.60`) cheapest | **NEW `gpt-6-luna`: `$0.10` in / `$0.50` out / `$0.01` cached** (4× cheaper than `gpt-4.1-mini` `$0.40/$1.60/$0.10`). Hinglish Noir quality unbenchmarked. | `S-602` (`EV-602`–`EV-604`) |
| **Google Gemini 2.5 Flash & Live** | `Gemini 2.5 Flash` `$0.30/$2.50/$0.03`; Live API `$0.03–$0.07/min` | **Plain `gemini-2.5-flash` is absent** from `aistudio.google.com/docs/pricing`; `$0.30/$2.50/$0.03` now belongs to **`Gemini 3.5 Flash-Lite`**. Current **`gemini-live-1`** is `$0.005/min` audio in + `$0.018/min` audio out (95% implicit cache discount); **`gemini-live-duplex-1`** is flat **`$0.09/min`**. Only `gemini-2.5-flash-image` explicitly shows a deprecation notice. | `S-608` (`EV-622`–`EV-625`) |
| **Sarvam Streaming Sample Rate** | Assumed native 8 kHz telephony STT | **Saaras V4 STT Streaming page states WAV/raw PCM at `16 kHz`** (so Twilio 8 kHz μ-law likely needs resampling!). **Bulbul V4 Flash TTS** confirms **`8 kHz–48 kHz`** output and native-script requirement for Hinglish (`Devanagari` + `Latin`). | `S-618`, `S-619` (`EV-612`, `EV-613`) |
| **Twilio CR Models & Bundling** | Implied `Nova-3` + `ElevenLabs v3/v4`; bundling unverified | AI Nutrition Facts still list **`Deepgram Nova2`** and **`ElevenLabs Flash 2 / Flash 2.5`** (NOT Nova-3 or v3/v4). Neither `S-222`, `S-614`, nor `S-615` states verbatim whether STT/TTS fees are bundled inside `$0.07/min`. | `S-222`, `S-614`, `S-615` (`EV-634`, `EV-635`) |

*Bonus unmodeled option discovered*: **Cartesia Managed Agents** dropped to **`$0.03/min`** (was `$0.06/min`), voices + STT included, LLM & external Twilio telephony separate (`S-607`, `EV-621`).

---

## 2. Official Source Inventory & Full-Text Audit (`S-601`–`S-620`)

All 20 URLs returned **HTTP 200** via `sanitize_and_fetch.py` (0 blocked / 403 / 404). However, **content completeness varied** — noted honestly below:

| ID | Final URL | Chars | SHA-256 (prefix) | Status / Honesty Note |
| :--- | :--- | :---: | :--- | :--- |
| `S-601` | `https://openai.com/business/pricing/#api` | 3,279 | `42cc8ae17aaf` | **JS/marketing shell only** (`openai.com/api/pricing/` redirected); NO token prices (`full_text_checked: false` in `EV-601`). |
| `S-602` | `https://developers.openai.com/api/docs/pricing` | 28,753 | `6afeb283f6b6` | **Full Markdown** — Standard, Fast, Batch, Realtime tables verified. No `gpt-realtime-mini` deprecation date found. |
| `S-603` | `https://deepgram.com/pricing` | 10,959 | `a4f35880fd13` | **Full Markdown** — Nova-3 promo/list, Flux, `$200` free credit, 150 concurrency verified. |
| `S-604` | `https://www.sarvam.ai/api-pricing` | 7,401 | `a4e50bb6e178` | **Partial HTML** — `₹0.49/min` STT, `₹2.00/1k` Bulbul V4 Flash, `₹3.00/1k` V3, `₹100` credit verified; **accordion hid diarization `₹0.59/min`**. |
| `S-605` | `https://elevenlabs.io/pricing/api` | 20,647 | `5a7d35b75e8d` | **Full Markdown** — `v4`, `v4 Turbo`, `v3`, `v3 Conversational`, `Flash/Turbo`, `Scribe v3` verified. |
| `S-606` | `https://elevenlabs.io/docs/overview/models` | 75,089 | `482f992699f3` | **Full Markdown** — Hindi (`hi`) verified on all 4 models; **no Devanagari-vs-Romanized guidance**. |
| `S-607` | `https://www.cartesia.ai/pricing` | 8,337 | `1cbb097ed23e` | **Full Markdown** — Free/Pro/Startup/Scale, credits, overage, `$0.03/min` Managed Agents verified. **No Hindi/latency mention.** |
| `S-608` | `https://aistudio.google.com/docs/pricing` | 123,671 | `61863566ef78` | **Full Markdown** — `3.5 Flash-Lite`, `2.5 Flash-Lite`, `2.5 Flash Native Audio`, `Live 1`, `Live Duplex 1` verified. Plain `2.5 Flash` absent. |
| `S-609` | `https://docs.fly.io/about/pricing` | 27,537 | `80c11f78ea1a` | **Full Markdown** — `shared-cpu-1x` 256MB `$2.19/mo`, Free `$5/mo` usage credit, egress tiers verified. |
| `S-610` | `https://docs.fly.io/networking/services` | 15,855 | `a289a42304f4` | **Full Markdown** — general proxy services (no WS timeout text; see `S-620`). |
| `S-611` | `https://docs.cloud.google.com/run/docs/triggering/websockets` | 9,402 | `fb7caadce0e5` | **Full Markdown** — 5 min default / 60 min max, 1,000 conc/container, active WS CPU billing verified. |
| `S-612` | `https://neon.com/pricing` | 31,074 | `eb8fbe060ab4` | **Full Markdown** — Free `$0/mo`, 1 GB/proj, 100 CU-hrs/proj, 5-min scale-to-zero verified. **1–3s wake time NOT stated.** |
| `S-613` | `https://raw.githubusercontent.com/pipecat-ai/pipecat/main/README.md` | 47,074 | `ae86c6ebb655` | **Full Markdown** — Twilio serializer, FastAPI WS, Silero VAD, Sarvam/Deepgram/ElevenLabs/Cartesia verified. **SmartTurn absent.** |
| `S-614` | `https://www.twilio.com/docs/voice/conversationrelay` | 11,095 | `ff111bdb133e` | **Full Markdown** — `dateModified: 2026-11-18`; AI Nutrition Facts verified. **No verbatim bundling clause.** |
| `S-615` | `https://www.twilio.com/docs/voice/twiml/connect/conversationrelay` | 109,373 | `2216a02652c0` | **Full Markdown** — `multi` requires Deepgram STT + ElevenLabs TTS. **No verbatim bundling clause.** |
| `S-616` | `https://raw.githubusercontent.com/pipecat-ai/pipecat/main/LICENSE` | 1,300 | `b0cf0f9c251e` | **Full text** — **BSD 2-Clause License** (`Copyright (c) 2024–2026, Daily`). |
| `S-617` | `https://docs.fly.io/reference/regions` | 4,428 | `573e0c5e7c4d` | **Full Markdown** — 17 active regions; **`bom` (Mumbai) absent** (`sin`, `iad` present). |
| `S-618` | `https://www.sarvam.ai/apis/speech-to-text` | 7,177 | `7365a7bd894c` | **Full HTML** — `Saaras V4`, 22 langs, `codemix`, `<250ms` median, `16 kHz` streaming PCM/WAV verified. |
| `S-619` | `https://www.sarvam.ai/apis/text-to-speech` | 9,622 | `2ad6e0e2e2d7` | **Full HTML** — `Bulbul V4 Flash`, `8–48 kHz`, `<250ms`, `₹20/10k chars`, native-script Hinglish note verified. |
| `S-620` | `https://docs.fly.io/networking/websockets` | 6,532 | `5db1170bb0f9` | **Full Markdown** — no proxy idle timeout, `1012`/`1001` close codes, 30s heartbeat & `min_machines_running = 1` verified. |

*Pre-archived Twilio pricing pages also checked*: [S-207.md](file:///Users/gauravrathore/Downloads/research/research_workspace/twilio-voice-npc/sources/S-207.md) (US Local number `$1.15/mo`, receive `$0.0085/min`, Media Streams `$0.0044/min`, Conversation Relay `$0.07/min`, current as of Dec 2026) and [S-222.md](file:///Users/gauravrathore/Downloads/research/research_workspace/twilio-voice-npc/sources/S-222.md) (Conversation Relay `$0.07/min`, `"Voice costs are calculated separately."`).

---

## 3. Verified Primary Pricing Matrix `[VENDOR-REPORTED]`

### 3.1 LLMs (per 1M tokens)
| Provider / Model | Input | Cached In | Output | Hinglish $/min* | Status / Source |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **OpenAI `gpt-6-luna`** | `$0.10` | `$0.01` | `$0.50` | **`$0.000320`** | New cheapest OpenAI option (`S-602`, `EV-604`) |
| **OpenAI `gpt-4o-mini`** | `$0.15` | `$0.075` | `$0.60` | `$0.000444` | Confirmed (`S-602`, `EV-603`) |
| **OpenAI `gpt-4.1-mini`** | `$0.40` | `$0.10` | `$1.60` | **`$0.001184`** | Confirmed (`S-602`, `EV-602`) |
| **Google `gemini-2.5-flash-lite`** | `$0.10` text (`$0.30` audio) | `$0.01` text | `$0.40` | `$0.000296` | Confirmed (`S-608`, `EV-625`) |
| **Google `gemini-3.5-flash-lite`** | `$0.30` | `$0.03` | `$2.50` | `$0.001200` | Matches old `2.5 Flash` blog rate (`S-608`, `EV-622`) |

*\*Hinglish usage assumption (unchanged from `track_C.md` for apples-to-apples delta): 2,000 input + 240 output tokens per minute.*

### 3.2 STT, TTS & Native Speech-to-Speech
| Category | Provider / Model | Verified Official Rate | $/min (@ 1m STT or 450 chars TTS) | Key Caveat / Source |
| :--- | :--- | :--- | :---: | :--- |
| **STT** | **Sarvam `Saaras V4`** | **`₹0.49/min`** PAYG | `$0.00529` @ `₹92.65/$` (`$0.00583` @ `₹84/$`) | Streaming doc lists `16 kHz` PCM/WAV; `₹100` free credit (`S-604`, `S-618`) |
| **STT** | **Deepgram `Nova-3 Multilingual`** | **`$0.0058/min` promo** (list `$0.0092`) | **`$0.00580`** promo / `$0.00920` list | **`$200` free credit** (no card, no expiry); 150 conc. (`S-603`) |
| **STT** | **Deepgram `Flux STT Multilingual`** | `$0.0078/min` | `$0.00780` | Confirmed (`S-603`, `EV-608`) |
| **TTS** | **Sarvam `Bulbul V4 Flash`** | **`₹2.00/1k chars`** (`₹20/10k`) | `$0.00971` @ `₹92.65/$` (`$0.01071` @ `₹84/$`) | `8–48 kHz`; `<250ms` TTFB; Hinglish requires native script (`S-604`, `S-619`) |
| **TTS** | **ElevenLabs `v4 Turbo` / `Flash v2.5`** | **`$0.04/1k chars`** | **`$0.01800`** | Hindi verified; `v4 Turbo` adds 90+ langs & audio tags (`S-605`, `S-606`) |
| **TTS** | **ElevenLabs `v4` / `v3`** | `$0.08/1k chars` | `$0.03600` | Hindi verified (`S-605`, `S-606`) |
| **TTS** | **Cartesia `Sonic-3.6`** | Pro `$5/mo` (100k credits = `~133 min` @ 750 chars/min; overage `$0.065/1k`) | `$0.0225`–`$0.0376` (incl.) / `$0.0293` overage | **Pro allows only 3 concurrent TTS**; Hindi NOT on pricing page (`S-607`) |
| **S2S** | **OpenAI `gpt-realtime-2.1-mini`** | `$10/1M` audio in (`$0.30` cached), `$20/1M` out | Variable (multi-turn growth) | No deprecation date on `S-602` |
| **S2S** | **Google `gemini-live-1`** | `$0.005/min` audio in, `$0.018/min` audio out (95% cache off) | **`$0.02300` single-pass floor** | Multi-turn re-processing & thinking tokens add cost (`S-608`) |
| **S2S** | **Google `gemini-live-duplex-1`** | `$0.09/min` session audio | **`$0.09000`** | Billed per second including silence (`S-608`) |

*FX Note*: Official Sarvam billing is in INR. Dec 2026 indicative spot FX from web search was `~₹92.65/USD` (snippet-only, **not** an archived primary bank source), so the TCO below presents **both** `₹84/USD` (conservative floor) and `₹92.65/USD` (indicative Dec 2026 spot).

---

## 4. Recomputed Two-Bucket TCO Table (Primary-Verified Numbers Only)

**Budgets (non-fungible)**:
- **Twilio Credit Bucket**: `$25.00` total − `$1.15/mo` US Local number = **`$23.85`** for voice minutes (`S-207`).
- **Cloud + AI API Bucket**: `$20.00/mo` — **`$17.81/mo` left** if Fly.io billed at `$2.19/mo` list, or **`$20.00/mo` left** if covered by Fly.io Free plan (`$5/mo` usage w/ card, `S-609`). Neon Postgres Free Tier = `$0.00/mo` (`S-612`).

| Stack | Twilio ($/min) | AI ($/min) | Combined ($/min) | 300 min (AI+Fly / Total*) | 600 min (AI+Fly / Total*) | 1,000 min (AI+Fly / Total*) | Cap on $25 Twilio | Cap on $20 AI (Fly $2.19 / $0) | **Hard Cap (Old `track_C`)** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A1. CR (bundled assumed) + `gpt-4.1-mini`** | `$0.0785` | `$0.00118` | `$0.07968` | `$2.55 / $27.25` | `$2.90 / $51.15` | `$3.37 / $83.02` | **303 min** | 15,042 / 16,891 | **303 min** (303) ❌ |
| **A2. CR (if EL `$0.04/1k` unbundled) + `gpt-4.1-mini`** | `$0.0785` | `$0.01918` | `$0.09768` | `$7.95 / $32.65` | `$13.70 / $61.95` | `$21.37 / $101.02` | **303 min** | 928 / 1,042 | **303 min** (303) ❌ |
| **B1a. MS + Sarvam (`₹84/$`) + `gpt-4.1-mini` + Bulbul V4F** | `$0.0129` | `$0.01773` | `$0.03063` | `$7.51 / $12.53` | `$12.83 / $21.72` | `$19.92 / $33.97` | 1,848 min | 1,004 / 1,127 | **1,004 / 1,127** (990) ✅ |
| **B1b. MS + Sarvam (`₹92.65/$`) + `gpt-4.1-mini` + Bulbul V4F** | `$0.0129` | `$0.01619` | `$0.02909` | `$7.05 / $12.07` | `$11.90 / $20.79` | `$18.38 / $32.43` | 1,848 min | 1,100 / 1,235 | **1,100 / 1,235** (990) ✅ |
| **B1c. MS + Sarvam (`₹92.65/$`) + `gpt-6-luna` + Bulbul V4F** | `$0.0129` | `$0.01532` | `$0.02822` | `$6.79 / $11.81` | `$11.38 / $20.27` | `$17.51 / $31.56` | 1,848 min | 1,162 / 1,305 | **1,162 / 1,305** (new) ✅ |
| **B2a. MS + DG Nova-3 PROMO + `gpt-4.1-mini` + EL v4 Turbo/Flash** | `$0.0129` | `$0.02498` | `$0.03788` | `$9.69 / $14.71` | `$17.18 / $26.07` | `$27.17 / $41.22` | 1,848 min | 712 / 800 | **712 / 800** (627) ✅ |
| **B2b. MS + DG Nova-3 LIST + `gpt-4.1-mini` + EL v4 Turbo/Flash** | `$0.0129` | `$0.02838` | `$0.04128` | `$10.71 / $15.73` | `$19.22 / $28.11` | `$30.57 / $44.62` | 1,848 min | 627 / 704 | **627 / 704** (627) ✅ |
| **B2c. MS + DG Nova-3 PROMO + `gpt-6-luna` + EL v4 Turbo/Flash** | `$0.0129` | `$0.02412` | `$0.03702` | `$9.43 / $14.45` | `$16.66 / $25.55` | `$26.31 / $40.36` | 1,848 min | 738 / 829 | **738 / 829** (new) ✅ |
| **C1. MS + Gemini Live 1 (single-pass floor†)** | `$0.0129` | `$0.02300` | `$0.03590` | `$9.09 / $14.11` | `$15.99 / $24.88` | `$25.19 / $39.24` | 1,848 min | 774 / 869 | **774 / 869**† (356) ⚠️ |
| **C2. MS + Gemini Live Duplex 1 (flat audio)** | `$0.0129` | `$0.09000` | `$0.10290` | `$29.19 / $34.21` | `$56.19 / $65.08` | `$92.19 / $106.24` | 1,848 min | 197 / 222 | **197 / 222** (new) ❌ |

*\*300/600/1,000-min columns assume Fly.io `$2.19/mo` paid list + Twilio `$1.15/mo` rental (subtract `$2.19` if personal org uses Fly.io Free plan). `†C1` (`$0.023/min`) is a single-pass floor (`$0.005` audio in + `$0.018` audio out) excluding thinking tokens and multi-turn audio re-reads.*

---

## 5. Verified Transport, Hosting & Orchestrator Verdict

1. **Transport Choice**: **Twilio Media Streams (`$0.0129/min` total Twilio leg) + Pipecat (BSD 2-Clause, `S-616`)** decisively beats ConversationRelay (`$0.0785/min`, `303 min` hard cap) on BOTH budget runway (**3.3×–4.3× more callable minutes**) AND voice-model currency (lets you use **Deepgram Nova-3 promo + ElevenLabs `v4 Turbo` or Sarvam `Saaras V4` + `Bulbul V4 Flash`**, whereas ConversationRelay Nutrition Facts still cite `Nova2` and `Flash 2 / Flash 2.5`).
2. **Hosting Choice**: **Fly.io (`shared-cpu-1x` 256MB, `$0` on Free plan `$5/mo` usage credit or `$2.19/mo` list)** beats Cloud Run (5-min default / 60-min max WS timeout, active CPU billing). **Deploy in `iad` (Ashburn, VA)** for US Twilio numbers or **`sin` (Singapore)** if optimizing RTT to Sarvam India — **do NOT write `bom` into `fly.toml`**, as Mumbai is no longer an active Fly.io region (`S-617`). Set `min_machines_running = 1` or `auto_stop_machines = "off"` plus ~30s ping/pong heartbeats (`S-620`).
3. **Database Choice**: **Neon Postgres Free (`$0/mo`, 1 GB/proj, 100 CU-hrs/proj, 5-min scale-to-zero, `S-612`)** confirmed. Measure real cold-wake latency during Sprint 0 (`1–3s` claim was unverified on `S-612`).

---

## 6. Remaining Unverified Gaps (Honest Disclosure)
1. **Twilio ConversationRelay `$0.07/min` STT/TTS Bundling**: Still NOT explicitly stated verbatim in `S-222`, `S-614`, or `S-615` — verify directly in Twilio Console billing before trusting `A1`.
2. **Sarvam Diarization (`₹0.59/min`) & Resampling**: Collapsed accordion in `S-604` omitted diarization; `S-618` specifies `16 kHz` PCM/WAV streaming input — verify if Pipecat's Sarvam STT plugin resamples Twilio 8 kHz μ-law automatically.
3. **Cartesia Hindi/Hinglish & `<90ms` Latency**: Absent from `cartesia.ai/pricing` (`S-607`); verify in Cartesia model docs if considering Cartesia (note Pro limits TTS to 3 concurrent requests).
4. **Pipecat SmartTurn**: Not listed in `pipecat/main/README.md` (`S-613`); verify separately in Pipecat docs.
5. **ElevenLabs Internal Latency Discrepancy & Devanagari Guidance**: `S-605` claims `~75ms` Flash / `~280ms` v3 Conv; `S-606` claims `~100ms†` Flash / `~165ms†` v3 Conv. Measure real PSTN TTFB in Sprint 0.
6. **Non-Primary FX Rate**: `₹92.65/USD` is from a Dec 2026 web-search snippet; actual INR card billing varies by FX fee + GST.
