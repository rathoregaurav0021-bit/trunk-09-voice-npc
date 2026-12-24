# Gate 2 Verification Report v2 (Post-Remediation): `twilio-voice-npc`

- **Date**: 2026-12-23
- **Verifier Isolation Mode**: Fresh Isolated Adversarial Subagent (zero access to drafting conversation; disk artifacts only)
- **Automated Script Run**: `scripts/verify_citations.py` (Executed **both** live online and `--offline`)
- **Overall Gate 2 Verdict (Combined Ledger)**: **`FAIL_REPAIR_REQUIRED`** *(strict deterministic script exit `1`; driven exclusively by legacy `EV-1xx`/`EV-2xx` schema/quote/network defects, 1 false-positive HTML-nav `MAJOR` on `EV-635`, and un-synced `01`–`07` specs)*
- **Remediated Tracks E/F/G Substantive Verdict**: **`PASS_WITH_DOWNGRADES`** *(0 real `MAJOR`, 0 `RETRACTED`, 0 `vertexaisearch` URLs, 0 archive/SHA-256 failures, 0 quote misses, 0 load-bearing non-full-text claims, 0 IPI findings, 100% math verified)*

> [!IMPORTANT]
> Old snippet-only Tracks C/D were properly retired to [`knowledge_base/superseded_snippet_ledger_v1.jsonl`](knowledge_base/superseded_snippet_ledger_v1.jsonl) (`137` lines). Zero `vertexaisearch` redirect URLs remain in `evidence_ledger.jsonl` (the single substring match in `EV-719` is inside `notes`: *"Direct primary text; replaces vertexaisearch snippet S-405."*).

---

## 1. Deterministic Script Results (`verify_citations.py`)

| Metric | Live Online | `--offline` |
| :--- | :---: | :---: |
| **Exit Code** | **`1`** | **`1`** |
| **Script Verdict** | `FAIL_REPAIR_REQUIRED` | `FAIL_REPAIR_REQUIRED` |
| **Total Claims (`evidence_ledger.jsonl`)** | `161` | `161` |
| **Unique `source_id` / Exact URLs / ArXiv-Normalized** | `98` / `94` / `93` (`97` queried) | `0` queried |
| **`full_text_checked: true`** | `140 / 161` (`87.0%`) | `140 / 161` (`87.0%`) |
| **Parse Errors** | **`0`** | **`0`** |
| **Schema Errors (`claims_with_schema_errors`)** | **`34`** *(2 `EV-1xx`, 32 `EV-2xx`, **0 E/F/G**)* | **`34`** |
| **Archive Integrity / SHA-256 Mismatches** | **`0`** | **`0`** |
| **Verbatim Quote Misses in Archive** | **`18`** *(all `EV-2xx`, **0 E/F/G**)* | **`18`** |
| **Suspicious Identifier Matches (`overlap < 0.60`)** | **`17`** *(1 `MAJOR` FP + 16 `MINOR`)* | `0` |
| **Load-Bearing Without Full Text** | **`10`** *(5 `EV-1xx`, 5 `EV-2xx`, **0 E/F/G**)* | **`10`** |
| **`EXACT` / `MINOR` / `MAJOR` / `RETRACTED`** | **`129` / `16` / `1` / `0`** | `0` / `0` / `0` / `0` |
| **`UNVERIFIED_NETWORK` / `OFFLINE_SKIPPED`** | **`15` / `0`** | `0` / `161` |
| **`vertexaisearch` Redirect URLs** | **`0`** | **`0`** |

### 1.1 Per-Track CITECHECK & Eligibility Breakdown

| Track | Total | `EXACT` | `MINOR` | `MAJOR` | `UNVERIFIED_NETWORK` | `full_text_checked: true` | Current `verified` | **Strictly Script-Eligible (`EXACT`+FT+SHA+Quote)** | **Eligible After Manual Title Review** | Kept `unverified` (Honest Gap) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A (`EV-1xx`)** | 33 | 21 | 2 | 0 | 10 | 20 | 20 | 10 | 12 (`EV-127/128` title update) | 21 (incl. 10 net/429, 5 LB no-FT) |
| **B (`EV-2xx`)** | 37 | 31 | 1 | 0 | 5 | 32 | 32 | 17 | 17 (18 quote misses!) | 20 (incl. 5 Devpost 403) |
| **E (`EV-5xx`)** | **25** | **25** | **0** | **0** | **0** | **25** | 0 | **`25`** | **`25`** | **0** |
| **F (`EV-6xx`)** | **35** | **32** | **2** | **1\*** | **0** | **33** | 0 | **`30`** | **`33`** | **2** (`EV-601`, `EV-620`) |
| **G (`EV-7xx`)** | **31** | **20** | **11** | **0** | **0** | **30** | 30 | **`19`** | **`30`** | **1** (`EV-730`) |
| **Total (`E+F+G`)** | **91** | **77** | **13** | **1\*** | **0** | **88** | **30** | **`74 / 91`** | **`88 / 91`** | **`3 / 91`** |
| **Grand Total** | **161** | **129** | **16** | **1\*** | **15** | **140** | **82** | **`101 / 161`** | **`117 / 161`** | **`44 / 161`** |

*\*`EV-635` (`S-615`) is a **false-positive `MAJOR`** caused by HTML `<title>` + nav-bar text concatenation (`overlap=0.2609`). The identical URL in Track G (`S-711`) extracted clean `<h1>` `"TwiML™ Voice: <ConversationRelay>"` (`overlap=0.50`).*

### 1.2 Audit of All 17 Flagged `MINOR`/`MAJOR` Matches (Zero Real Mismatches)

| Claim(s) | Source | Grade | Overlap | Root Cause & Disposition |
| :--- | :--- | :---: | :---: | :--- |
| `EV-635` | `S-615` | `MAJOR` (FP) | `0.26` | Twilio nav bar concatenated into `<title>` on `twiml/connect/conversationrelay`. Same URL as `S-711`. **Genuine; normalize `source_title` or patch extractor.** |
| `EV-632`, `EV-633` | `S-613`, `S-616` | `MINOR` | `0.00` | `raw.githubusercontent.com` plain-text `README.md` / `LICENSE` expose no HTML `<title>`/`<h1>`. **Genuine HTTP 200 full-text verified.** |
| `EV-701`–`EV-703` | `S-701` | `MINOR` | `0.00` | Twilio raw Markdown `.md` URL (`webhook.md`) exposes no HTML `<title>`/`<h1>`. **Genuine; currently stamped `verified`/`EXACT` — document override.** |
| `EV-708`, `EV-709` | `S-715` | `MINOR` | `0.40` | Page `<h1>` is bare `"Onboarding"`; cited title adds `"ConversationRelay ... (Twilio Docs)"`. **Genuine.** |
| `EV-710`, `EV-711` | `S-711` | `MINOR` | `0.50` | Page `<h1>` `"TwiML™ Voice: <ConversationRelay>"` vs `"TwiML Voice: <ConversationRelay> (Twilio Docs)"`. **Genuine.** |
| `EV-712`, `EV-731` | `S-717` | `MINOR` | `0.44` | Page `<h1>` `"Getting and sending WebSocket messages"` vs `"ConversationRelay WebSocket Messages (Twilio Docs)"`. **Genuine.** |
| `EV-713` | `S-720` | `MINOR` | `0.36` | Page `<h1>` `"Dialing Permissions - Countries resource"` vs cited title with parenthetical suffix. **Genuine.** |
| `EV-718` | `S-704` | `MINOR` | `0.40` | Page `<h1>` `"Programmable Messaging and A2P 10DLC"` vs `"US A2P 10DLC Overview (Twilio Docs)"`. **Genuine.** |
| `EV-127`, `EV-128` | `S-118` | `MINOR` | `0.50` | arXiv `2603.06373` title updated from *"Doctor or Patient?..."* to *"DASHA: Diarization-Aware Speech-LLM ASR for Healthcare in Code-Switched Indic Doctor-Patient Conversations"*. **Repair `source_title`.** |
| `EV-212` | `S-224` | `MINOR` | `0.40` | Page `<h1>` is bare `"Quickstart"` vs `"Twilio Agent Connect Quickstart"`. **Genuine (quote miss still needs repair).** |

### 1.3 Cross-Track Source Deduplication Note
Five URL/arXiv pairs appear under two `source_id`s across legacy A/B and rebuilt F/G (`98` `source_id`s = **`93`** distinct canonical documents): `S-201`/`S-614`, `S-202`/`S-717`, `S-208`/`S-716`, `S-615`/`S-711`, and `S-120`/`S-718` (`2509.22651`). Deduplicate counts when reporting unique effective citations.

### 1.4 Legacy `UNVERIFIED_NETWORK` Claims (`15`, zero in E/F/G)
- **Track A (`10`)**: `S-105` (`2410.00037`, HTTP 429), `S-103` (`2503.04721`, timeout), `S-122` (`2510.07838`, timeout), `S-104` (`2604.04847`, HTTP 429 — 5 claims `EV-111`–`EV-115`), `S-107` (`2508.19288`, timeout). Transient arXiv API throttling/timeouts during sequential audit.
- **Track B (`5`)**: `EV-201`–`EV-205` (`S-212`/`S-213`, `twilio.devpost.com` HTTP 403 anti-bot). Correctly not bypassed.

---

## 2. Mathematical & Primary-Source Spot-Check Audits

### 2.1 Track E: Exact Clopper-Pearson Binomial Upper Bounds (`k = 0`)
Independently recomputed in Python via exact closed-form `1 - alpha**(1/n)` (mathematically identical to `scipy.stats.beta.ppf(1-alpha, 1, n)`; `scipy` not installed):

| `n` (`k=0`) | Rule of Three (`3/n`) | CP 1-Sided 95% | CP 2-Sided 95% | CP 1-Sided 99% | Matches `track_E_leakage.md`? |
| :---: | :---: | :---: | :---: | :---: | :---: |
| `30` | `10.00%` | **`9.50%`** | **`11.57%`** | `14.23%` | **Exact match** |
| `50` | `6.00%` | **`5.82%`** | **`7.11%`** | `8.80%` | **Exact match** |
| `100` | `3.00%` | **`2.95%`** | **`3.62%`** | `4.50%` | **Exact match** |
| `150` | `2.00%` | **`1.98%`** | **`2.43%`** | `3.02%` | **Exact match** |
| `300` | `1.00%` | **`0.99%`** | **`1.22%`** | `1.52%` | **Exact match** |
| `598` | `0.50%` | **`0.50%`** | **`0.61%`** | `0.77%` | **Exact match** |

- Minimum `n` (`k=0`, 95% CI, 1-sided / 2-sided): `≤10%` → **`29 / 36`**, `≤5%` → **`59 / 72`**, `≤2%` → **`149 / 183`**, `≤1%` → **`299 / 368`** — **all exact matches**.
- Spot-checked primary arXiv HTML files: `S-501` (`279k`, `2.9%`/`6.3%`/`6.4%`), `S-502` (`126k`/`46k`, `97%`/`84%`), `S-503` (`17.7% → 86.2%`, `99.9%`, `5.3%`), `S-504` (`500-word confidential report with 90% accuracy over 20 dialogue turns`), `S-505` (`439` games, `7.75×`, `21.9%` vs `3.5%`), `S-506` (`0.33±0.010 → 0.36±0.010`, GPT-4 `0.13±0.009`), `S-508` (`71.98%`/`60.15%`/`70.44%`/`73.08%`/`20.26%`), `S-509` (`0.95`, `0.28`, `98.19 → 87.79`), `S-510` (`39.25`, `57.03`, `64.63`), `S-512` (`109%`, `HMAC`), `S-513` (`+46.7%`, `7.83`), `S-514` (`0.63`, `0.50`, `~61%` vs `~7.39%`), `S-515` (`82.1%`/`55.4%`/`10.7%`/`21.4%`, verbatim `"block 64–72% of benign prompts"`). **100% PASS.**

### 2.2 Track F: Recomputed Two-Bucket TCO Table (Every Cell Verified in Python)
Unit prices verified directly in archived `S-6XX` / `S-2XX` files:
- `S-602`: `gpt-6-luna` `$0.10/$0.50/$0.01` (`$0.000320/min`), `gpt-4o-mini` `$0.15/$0.60/$0.075` (`$0.000444/min`), `gpt-4.1-mini` `$0.40/$1.60/$0.10` (`$0.001184/min`).
- `S-603`: Deepgram `Nova-3 Multilingual` `$0.0058/min` promo (`was $0.0092/min`), `Flux` `$0.0078/min`, `$200` credit.
- `S-604` / `S-618` / `S-619`: Sarvam `₹0.49/min` STT (`16 kHz` WAV/raw PCM streaming confirmed), Bulbul V4 Flash `₹2.00/1k` chars (`8–48 kHz` output + *"code-mixed text such as Hinglish works when each language is written in its own script"* verbatim).
- `S-605` / `S-606`: ElevenLabs `v4 Turbo` `$0.04/1k` (`~100ms`), `v3 Conversational` `$0.04/1k` (`~280ms` on `S-605` vs `~165ms†` on `S-606`), `Flash` `~75ms`, `v4` `$0.08/1k`, Hindi confirmed.
- `S-608`: `gemini-live-1` `$0.005/min` in + `$0.018/min` out; `gemini-live-duplex-1` `$0.09/min`; `gemini-3.5-flash-lite` present (`$0.30/$2.50/$0.03`); plain `gemini-2.5-flash` absent.
- `S-609` / `S-617`: Fly.io `shared-cpu-1x` 256MB `$2.19/mo`; Free plan `$5/mo` usage w/ card; **`bom` absent** from active regions (`sin`, `iad` present).
- `S-207` / `S-222`: US Local `$1.15/mo`, receive `$0.0085/min`, Media Streams `$0.0044/min` (`$0.0129/min`), ConversationRelay `$0.07/min` (`$0.0785/min`, `"Voice costs are calculated separately."`).

| Stack | Tw $/m | AI $/m | Comb $/m | 300m (AI/Tot) | 600m (AI/Tot) | 1000m (AI/Tot) | Tw Cap | AI Cap (Paid / Free) | Match? |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A1** CR(bundled)+4.1m | `0.0785` | `0.00118` | `0.07968` | `$2.55/$27.25` | `$2.90/$51.15` | `$3.37/$83.02` | `303` | `15,042 / 16,891` | **Exact** |
| **A2** CR(EL unbundled)+4.1m | `0.0785` | `0.01918` | `0.09768` | `$7.95/$32.65` | `$13.70/$61.95` | `$21.37/$101.02` | `303` | `928 / 1,042` | **Exact** |
| **B1a** MS+Sarvam(`₹84/$`)+4.1m | `0.0129` | `0.01773` | `0.03063` | `$7.51/$12.53` | `$12.83/$21.72` | `$19.92/$33.97` | `1,848` | `1,004 / 1,127` | **Exact** |
| **B1b** MS+Sarvam(`₹92.65/$`)+4.1m | `0.0129` | `0.01619` | `0.02909` | `$7.05/$12.07` | `$11.90/$20.79` | `$18.38/$32.43` | `1,848` | `1,100 / 1,235` | **Exact** |
| **B1c** MS+Sarvam(`₹92.65/$`)+6luna | `0.0129` | `0.01532` | `0.02822` | `$6.79/$11.81` | `$11.38/$20.27` | `$17.51/$31.56` | `1,848` | `1,162 / 1,305` | **Exact** |
| **B2a** MS+DGpromo+4.1m+ELv4T | `0.0129` | `0.02498` | `0.03788` | `$9.69/$14.71` | `$17.18/$26.07` | `$27.17/$41.22` | `1,848` | `712 / 800` | **Exact** |
| **B2b** MS+DGlist+4.1m+ELv4T | `0.0129` | `0.02838` | `0.04128` | `$10.71/$15.73` | `$19.22/$28.11` | `$30.57/$44.62` | `1,848` | `627 / 704` | **Exact** |
| **B2c** MS+DGpromo+6luna+ELv4T | `0.0129` | `0.02412` | `0.03702` | `$9.43/$14.45` | `$16.66/$25.55` | `$26.31/$40.36` | `1,848` | `738 / 829` | **Exact** |
| **C1** MS+GemLive1(floor) | `0.0129` | `0.02300` | `0.03590` | `$9.09/$14.11` | `$15.99/$24.88` | `$25.19/$39.24` | `1,848` | `774 / 869` | **Exact** |
| **C2** MS+GemLiveDup1 | `0.0129` | `0.09000` | `0.10290` | `$29.19/$34.21` | `$56.19/$65.08` | `$92.19/$106.24` | `1,848` | `197 / 222` | **Exact** |

**Every single cell matches unrounded Python computation identically (`0` arithmetic errors).**

### 2.3 Track G: Primary Legal, Security & Turn-Taking Spot-Checks
- **`S-709.md` (`SB24-205`)**: Signed/effective `May 17, 2024`; original high-risk compliance date `February 1, 2026`. **Confirmed.**
- **`S-712.md` (`SB25B-004`)**: Approved `August 28, 2025`, effective `November 25, 2025`, delays `SB24-205` to `June 30, 2026`. **Confirmed.**
- **`S-713.md` (`SB26-189`)**: Signed Act `05/14/2026`; *"repeals and reenacts those provisions with new requirements regarding the use of automated decision-making technology in consequential decisions"* (L34); `January 1, 2027` effective date; exact consequential decision categories (`education, employment, housing, financial or lending services, insurance, health-care services, or essential government services and public benefits`, L36); 60-day AG cure prior to `January 1, 2030` (L44). **Confirmed.**
- **`S-714.md` (`FCC-24-17A1.pdf`)**: `Adopted: February 2, 2024; Released: February 8, 2024`, `CG Docket No. 23-362`; bars `"live agent"` carve-out (L149/L166); statutory verbs `"make"`/`"initiate"` under `47 U.S.C. § 227(b)(1)(A)` (L194). **Confirmed.**
- **`S-708.md` (`BPC § 17941`)**: Current as of `January 01, 2026`; prohibits `"online"` bot communication with intent to mislead for purchase/sale or election vote; clear & conspicuous disclosure safe harbor. **Confirmed.**
- **`S-710.md` (`10DLC`) & `S-716.md` (`US SMS Pricing`)**: Standard `$44` + `$15` vetting + `$1.50–$10/mo`; Low-volume `$4` + `$15` + `$1.50–$10/mo`; Sole proprietor `$4` + `$15` + `$2/mo`; `"under one week"` campaign estimate; base SMS `$0.0083`/seg, failed `$0.001`, AT&T `$0.0035`, T-Mobile `$0.0045` out, Verizon `$0.005` out. **Confirmed.**
- **`S-715.md` (ConversationRelay Onboarding)**: Verbatim `X-Twilio-Signature` header on initial WebSocket handshake validated with Twilio auth token + request URL; mandatory acceptance of **Predictive and Generative AI/ML Features Addendum**. **Confirmed.**
- **`S-701.md`–`S-703.md` & `S-719.md`**: `HMAC-SHA256` & `"varies by SDK and version"` in `S-701.md`; `X-Twilio-Webhooks-Signature-Settings` in `S-703.md`; `Talking Turns` (`32.5%` / `13.2%` / `11.8%` / `0.2%`) in `S-719.md`. **Confirmed.**

---

## 3. Co-STORM, Bias & IPI Hygiene Checklist
- [x] **0** external Markdown image embeds `![](https://...)` in `track_E`, `track_F`, `track_G`, `ledger_track_E/F/G`, and **all** `sources/S-5XX.md`, `S-6XX.md`, `S-7XX.md`.
- [x] **0** Indirect Prompt Injection (IPI) directives detected across `track_E`, `track_F`, `track_G`, and `ledger_track_E/F/G`.
- [x] **0** anti-bot / Cloudflare / SSL-verification bypasses attempted (9 blocked gov/SPA/SSL targets honestly logged in `track_G_primary_security_legal.md` §5).
- [x] Vendor-reported pricing/latency claims carry `vendor_reported: true` / `[VENDOR-REPORTED]`.
- [ ] **`contradictions.md` and specs `01`–`07` NOT YET UPDATED** with Tracks E/F/G (see Section 4).

---

## 4. Remaining Defects & Required Fixes (Before Final Sign-Off)

1. **Mechanical `evidence_ledger.jsonl` Repairs (Fixes `verify_citations.py` exit `1` → clean gate)**:
   - **34 schema errors**: Flip `verification_status: "verified"` claims lacking `EXACT`/`SUPPORTED` grades (`EV-127`, `EV-128`, 32 `EV-2xx`) or populate/reconcile `citecheck_grade` & `fact_grade` properly.
   - **18 quote misses (`EV-2xx`)**: Re-extract exact substrings from `sources/S-2XX.md` (or downgrade those claims if unprovable).
   - **10 load-bearing `full_text_checked: false` (`EV-107`, `116`, `119`, `120`, `131`, `201`–`205`)**: Retrieve full text or downgrade `is_load_bearing: false` / mark `[ASSUMPTION — NEEDS SPIKE]`.
   - **11 Track G `verified`/`MINOR` mismatches** (`EV-701`–`EV-703`, `EV-708`–`EV-713`, `EV-718`, `EV-731`) + **`EV-635` FP `MAJOR`**: Align `source_title` with live `<h1>` where applicable (e.g. `S-711`/`S-615`, `S-715`, `S-717`, `S-720`, `S-704`) and note raw-`.md`/LICENSE endpoints (`S-613`, `S-616`, `S-701`) lack HTML `<title>`.
   - **1 `MINOR` arXiv title drift**: Update `S-118` (`EV-127`/`EV-128`) title to *"DASHA: Diarization-Aware Speech-LLM ASR for Healthcare in Code-Switched Indic Doctor-Patient Conversations"*.
   - **Flip verified E/F counts**: Flip **25** `EV-5xx` + **30** strict `EV-6xx` (**+3** = **33** after title/parser reconciliation) to `citecheck_grade: "EXACT"`, `fact_grade: "SUPPORTED"`, `verification_status: "verified"`. Keep `EV-601`, `EV-620`, `EV-730` as `unverified`.
2. **Stale Downstream Specs Must Be Rewritten to Incorporate Tracks E/F/G**:
   - `01_evidence_synthesis_mlr.md`, `02_solution_options_adrs.md`, `04_technical_design_rfc.md`, `05_implementation_plan_rtm.md`, `07_executive_summary.md`: **still contain `bom`** (Mumbai is NOT in Fly.io's 17 regions → switch to `iad` or `sin`), zero mentions of `gpt-6-luna`, `SB26-189`, or `Clopper-Pearson`.
   - `03_prd_ears_spec.md` & `05_implementation_plan_rtm.md`: **still cite `0/30`**.
   - `04_technical_design_rfc.md`: **still includes `forbidden_topics`**.
   - `knowledge_base/contradictions.md`: still reflects pre-remediation Track C/D assumptions (needs updates for `C-004` bundling check, `C-008` `SB26-189` & `FCC 24-17`, `C-010` Fly.io Free `$5/mo` credit & `bom` removal, plus `EV-605/606` ElevenLabs latency discrepancy).
3. **Honest External Gaps (Carry as Sprint-0 / Pre-Prod Spikes)**:
   - India DPDP Rules 2025 (`G.S.R. 846(E)`) & TRAI 2025 (403 Akamai / SSL error — manual browser check before commercial launch).
   - Twilio CR `$0.07/min` STT/TTS bundling (Console billing check) & live `RequestValidator` on `wss://` upgrade + AI/ML Features Addendum acceptance.
   - Sarvam `16 kHz` streaming resampling check in Pipecat, diarization `₹0.59/min` hidden accordion, and FX rate (`₹92.65/$` indicative snippet vs `₹84/$` floor).
   - Cartesia Hindi/latency & Pipecat SmartTurn verification; ElevenLabs `S-605` vs `S-606` latency conflict.
