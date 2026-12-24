# Track G Knowledge Base: Primary-Verified Security, Legal/Regulatory Texts & Independent Turn-Taking Sources

- **Worker**: W-G (Loophole #1 Remediation — Primary Verification)
- **Date**: 2026-12-23
- **Scope**: Replaces Track D's `0/32` snippet-only (`vertexaisearch`) provenance for security, Twilio telephony/A2P compliance, OWASP LLM risks, US/India regulatory texts, and independent turn-taking latency research.
- **Verification Discipline**: **Every `full_text_checked: true` claim (`30/31`)** in [`ledger_track_G.jsonl`](ledger_track_G.jsonl) carries an **exact byte-for-byte verified `verbatim_quote`** matched inside its SHA-256 archived primary file (`sources/S-701.md`–`S-720.md`). Zero `vertexaisearch` redirects; zero anti-bot/Cloudflare/SSL bypasses; zero external image embeds.

---

## 1. Archive & Verification Summary

| Metric | Count | Details |
| --- | ---: | --- |
| Archived primary files (`sources/S-701.md`–`S-720.md`) | **20** | 18 full-text docs/statutes/PDF/HTML paper + 1 abstract-only (`S-718`) + 1 product pricing page (`S-710`) |
| Schema-valid claims (`ledger_track_G.jsonl`) | **31** | `EV-701`–`EV-731` |
| `full_text_checked: true` (`verified`, `EXACT` / `SUPPORTED`) | **30** | Byte-for-byte substring & SHA-256 checked against archived files |
| `full_text_checked: false` (`unverified`, `PENDING`) | **1** | `EV-730` (`S-718`, `arXiv:2509.22651` abstract only) |
| Honestly logged blocked / JS-SPA / SSL-error targets | **9** | Listed explicitly in Section 5 (never bypassed) |

---

## 2. Critical Corrections & Nuances vs Old `track_D.md`

| Topic | Old `track_D.md` (Snippet) | Primary-Verified Reality (`sources/S-7XX.md`) | Impact |
| --- | --- | --- | --- |
| **Colorado AI Act (`SB24-205` → `SB25B-004` → `SB26-189`)** | Cited IRMI snippet (`S-410`) saying CO mandates AI-interaction disclosure under `SB24-205` with **no amendment or date** (`EV-414`). | **`SB24-205`** (`S-709`, May 17, 2024; orig. eff. Feb 1, 2026) was delayed by **`SB25B-004`** (`S-712`, signed Aug 28, 2025; eff. Nov 25, 2025) to **June 30, 2026**, and **REPEALED & REENACTED** by **`SB26-189`** (`S-713`, signed **May 14, 2026**), effective **January 1, 2027**. `SB26-189` narrows obligations to **covered ADMT** used for **consequential decisions** (education, employment, housing, finance, insurance, healthcare, essential gov services/benefits) with a 60-day AG cure period before Jan 1, 2030. | **HIGH**: A free mystery-game voice NPC is **not** a "consequential decision" covered ADMT under `SB26-189`. Upfront AI disclosure remains best practice (and CA safe harbor). |
| **FCC 24-17 (`TCPA` AI Voice Ruling)** | Cited only release date `Feb 8, 2024` and claimed an explicit FCC inbound-exclusion quote (`EV-411`, `EV-412`). | Official PDF (`S-714`, `FCC-24-17A1.pdf`, `pdftotext -layout`): **Adopted Feb 2, 2024; Released Feb 8, 2024** (`CG Docket No. 23-362`). Explicitly bars any `"live agent"` carve-out (`EV-723`). **No explicit inbound-exemption paragraph appears in FCC 24-17** — inbound exclusion flows from the statutory verbs `"make"` / `"initiate"` under 47 U.S.C. § 227(b)(1)(A) (`EV-724`). | **MEDIUM-HIGH**: Do not misquote FCC 24-17 as containing an express inbound safe-harbor sentence; ground inbound-only MVP in `"initiate"/"make"`. |
| **California SB 1001 (`BPC § 17941`)** | Summarized as barring misleading commercial/political bots with upfront disclosure safe harbor (`EV-413`). | FindLaw statutory text (`S-708`, updated Jan 1, 2026; `leginfo` was `ROBOTS_DISALLOWED`, `justia` was Cloudflare 403): prohibits using a bot **`"online"`** with **intent to mislead** to deceive a CA user to **incentivize a purchase/sale or influence an election vote** (`EV-725`). | **MEDIUM**: PSTN telephony isn't unambiguously `"online"` and a free hackathon game lacks commercial/electoral intent — keep brief upfront disclosure anyway to lock in the statutory safe harbor. |
| **Twilio WebSocket Signature & Shared Keys** | Conflated standard Auth Token HMAC-SHA1 and proxy `X-Forwarded-*` rules onto WS upgrades (`EV-401`, `EV-405`). | Official Twilio **ConversationRelay Onboarding** (`S-715`) confirms **`X-Twilio-Signature` IS sent on the initial WebSocket handshake request** and validates with the **Twilio auth token** and request URL (`EV-708`). **HTTP Webhook docs** (`S-701`–`S-703`) separately add **Shared Keys** (`HMAC-SHA256` / `HMAC-SHA1`, `X-Twilio-Webhooks-Signature-Settings: key=<sharedKeyId>,algorithm=<algorithm>`, `bodySHA256` for JSON), explicitly warning SDK helper support **`"varies by SDK and version"`** (`EV-703`). `S-715` does **not** document `wss://` vs `https://` proxy edge cases or Shared Keys on WS upgrades. Also surfaced a **new mandatory Console step**: accepting the **Predictive & Generative AI/ML Features Addendum** (`EV-709`). | **HIGH**: Spike `RequestValidator` on live ConversationRelay `wss://` upgrade; pair with single-use `<Parameter>` token binding in `setup.customParameters` (`EV-712`). |
| **Twilio US A2P 10DLC Fees & Timeline** | Cited `~$4.50` Sole Prop / `~$46.00` Standard + `~$15` vetting and `"5–7 business days"` (`EV-420`, `EV-421`). | Live Twilio `10DLC` product page (`S-710`) lists **Sole Proprietor: `$4` brand + `$15` vetting + `$2/mo`** (`$19` upfront), **Low-Volume Standard: `$4` + `$15` + `$1.50–$10/mo`**, **Standard: `$44` + `$15` + `$1.50–$10/mo`** (`$59` upfront), estimating **`"under one week"`** for campaign approval (`EV-714`, `EV-715`). **`"5-7 business days"`** in Twilio docs (`S-705`) specifically refers to **manual brand identity status appeals** (`EV-716`). Base US 10DLC SMS (`S-716`): **`$0.0083`/seg** out/in + **`$0.001`** failed-message fee + Long-Code carrier fees (AT&T `$0.0035` out/in, T-Mobile `$0.0045` out / `$0.0025` in, Verizon `$0.005` out, US Cellular `$0.005` out / `$0.0025` in) (`EV-717`). *(Note: JS-only Help Center `1260803965530` returned empty statically — `$4/$44` vs older `$4.50/$46` discrepancy flagged.)* | **MEDIUM**: Still consumes **76%–100%+** of `$25` Twilio credit; keep outbound clue SMS deferred from P0 MVP. |
| **India DPDP Rules 2025 (`G.S.R. 846(E)`)** | Cited only Rule 8 erasure upon purpose-end/withdrawal + 3-yr Third Schedule cap (`EV-417`, `EV-431`). | Official `meity.gov.in` & `pib.gov.in` returned **HTTP 403 Akamai Access Denied** (not bypassed; **zero** `full_text_checked: true` claims). Unverified secondary `search_web` leads additionally flag **Rule 8(2) 48-hour pre-erasure notice** and **Rule 8(3) 1-year minimum retention floor** for personal/traffic logs (Seventh Schedule) — creating tension with a naive 30-day purge if DPDP applies commercially. | **FLAGGED GAP**: Needs manual browser inspection of Official Gazette PDF `G.S.R. 846(E)` before commercial deployment. |
| **Independent Voice Turn-Taking Evidence** | Relied on blog snippets (`Coval`, `VoiceAIAgencies`, `LiveTok`, `FutureAGI`). | Full HTML academic paper **`Talking Turns` (`arXiv:2503.01174v1`, `S-719`)** provides vendor-independent empirical baseline: speaker-turn gaps occupy **32.5%** of cumulative duration in a **cascaded** system vs **13.2%** (**GPT-4o**) and **11.8%** (**Moshi**), with GPT-4o exhibiting only **0.2%** overlapping speech (`EV-729`). | **HIGH**: Anchors latency-masking design in independent White-tier evidence rather than vendor claims. |

---

## 3. Verified Primary Security & Compliance Matrix

| Domain | Control / Rule | Primary Source | Verified Exact Requirement | EV |
| --- | --- | --- | --- | --- |
| **HTTP Webhook Signing** | `X-Twilio-Signature` + Shared Keys | `S-701`, `S-702`, `S-703` | Default Auth Token + `HMAC-SHA1`; optional Shared Keys via Webhooks Config API (`HMAC-SHA256`/`HMAC-SHA1`) signaled by `X-Twilio-Webhooks-Signature-Settings: key=<sharedKeyId>,algorithm=<algorithm>`. Check Python SDK version before switching. | `EV-701`–`EV-703`, `EV-705`, `EV-707` |
| **TLS & JSON Webhooks** | CA Cert + `bodySHA256` | `S-702` | Self-signed certs rejected (use Let's Encrypt or managed CA TLS). JSON webhooks append `bodySHA256` query param for raw-body SHA-256 verification. | `EV-704`, `EV-706` |
| **ConversationRelay WS** | Handshake Signature + `wss://` + Token Binding | `S-711`, `S-715`, `S-717` | `url` must start with `wss://`; initial WS handshake includes `X-Twilio-Signature` (Auth Token); `<Parameter>` tags arrive in `setup.customParameters` for nonce/`CallSid` binding. Accept **AI/ML Features Addendum** in Console first. Turn Detection is **not** PCI/HIPAA compliant. | `EV-708`–`EV-712`, `EV-731` |
| **Toll Fraud / Geo Control** | `DialingPermissions` API | `S-720` | Restrict per-E.164 country `low_risk_numbers_enabled` and `high_risk_special_numbers_enabled` (premium/special-service ranges) in Console/API. Keep zero outbound dialing in MVP. | `EV-713` |
| **US A2P 10DLC SMS** | Registration Fees & Penalties | `S-704`, `S-705`, `S-710`, `S-716` | Sole Prop (no EIN): `$4` + `$15` vetting + `$2/mo`; Low-Vol: `$4` + `$15` + `$1.50–$10/mo`; Standard: `$44` + `$15` + `$1.50–$10/mo`. Approval est. `<1 week` (manual identity appeal `5-7 business days`). Unregistered traffic incurs extra carrier fees; `$0.0083`/seg base + carrier surcharges + `$0.001` failed fee. | `EV-714`–`EV-718` |
| **OWASP LLM Security** | `LLM01:2025` & `LLM07:2025` | `S-706`, `S-707` | Direct & Indirect Prompt Injection (`LLM01`) can override instructions; **system prompts are neither secrets nor security controls** (`LLM07`) — enforce spoiler gates, auth, and state in deterministic Python code. | `EV-719`–`EV-721` |
| **US TCPA (`FCC 24-17`)** | Outbound AI Voice Ban | `S-714` | Adopted Feb 2 / Released Feb 8, 2024: AI human-voice generation = `"artificial or prerecorded voice"` with zero `"live agent"` carve-out. Keep MVP **100% inbound** (statutory verb `"make"`/`"initiate"`). | `EV-722`–`EV-724` |
| **California `SB 1001`** | `BPC § 17941` Bot Disclosure | `S-708` | Prohibits misleading `"online"` bots deceiving CA residents for commercial purchase or election vote; clear, conspicuous disclosure provides liability safe harbor. | `EV-725` |
| **Colorado AI Act** | `SB24-205` → `SB25B-004` → `SB26-189` | `S-709`, `S-712`, `S-713` | `SB26-189` (signed May 14, 2026) repeals/reenacts `SB24-205` effective **Jan 1, 2027**, covering **ADMT in consequential decisions** only (60-day AG cure through Jan 1, 2030). | `EV-726`–`EV-728` |
| **Independent Latency** | `Talking Turns` & `VoiceAssistant-Eval` | `S-719`, `S-718` | Full HTML `arXiv:2503.01174v1`: cascaded turn gap = **32.5%** vs GPT-4o **13.2%** vs Moshi **11.8%** (`0.2%` overlap for GPT-4o). `arXiv:2509.22651` abstract-only (`full_text_checked: false`). | `EV-729`, `EV-730` |

> *Legal disclaimer*: Architectural compliance analysis only, not legal advice.

---

## 4. Complete Archived Source Register (`S-701`–`S-720`)

| Source ID | Title / Primary URL | Retrieved (UTC) | SHA-256 (prefix) | Status |
| --- | --- | --- | --- | --- |
| `S-701` | Twilio API Security Reference (`.../api-security-reference-guide/webhook.md`) | `2026-12-23T17:02:24Z` | `ae764e738b` | Full-text |
| `S-702` | Twilio Secure Webhooks (`.../usage/webhooks/webhooks-security`) | `2026-12-23T17:02:25Z` | `16d8848c6e` | Full-text |
| `S-703` | Twilio Sign Webhooks with Shared Keys (`.../webhook-shared-keys`) | `2026-12-23T17:04:26Z` | `8d0c1ad307` | Full-text |
| `S-704` | Twilio US A2P 10DLC Overview (`.../compliance/a2p-10dlc`) | `2026-12-23T17:02:27Z` | `ad856c148d` | Full-text |
| `S-705` | Twilio A2P 10DLC Collect Business Info (`.../collect-business-info`) | `2026-12-23T17:02:28Z` | `cc69e00cc8` | Full-text |
| `S-706` | OWASP `LLM01:2025` Prompt Injection (`genai.owasp.org/llmrisk/llm01-prompt-injection/`) | `2026-12-23T17:02:24Z` | `64e6271906` | Full-text |
| `S-707` | OWASP `LLM07:2025` System Prompt Leakage (`.../llm072025-system-prompt-leakage/`) | `2026-12-23T17:02:52Z` | `1897ca21d3` | Full-text |
| `S-708` | California `BPC § 17941` (`codes.findlaw.com/.../bpc-sect-17941/`) | `2026-12-23T17:03:36Z` | `ebd1e9a236` | Full-text |
| `S-709` | Colorado `SB24-205` (`leg.colorado.gov/bills/sb24-205`) | `2026-12-23T17:02:33Z` | `8ab035e4e3` | Full-text |
| `S-710` | Twilio 10DLC Product Page (`twilio.com/en-us/phone-numbers/a2p-10dlc`) | `2026-12-23T17:04:37Z` | `371e930b88` | Full-text |
| `S-711` | Twilio `<ConversationRelay>` TwiML (`.../connect/conversationrelay`) | `2026-12-23T17:03:39Z` | `2216a02652` | Full-text |
| `S-712` | Colorado `SB25B-004` (`leg.colorado.gov/bills/sb25b-004`) | `2026-12-23T17:03:09Z` | `87d0d86828` | Full-text |
| `S-713` | Colorado `SB26-189` (`leg.colorado.gov/bills/sb26-189`) | `2026-12-23T17:03:13Z` | `6ec25f9e62` | Full-text |
| `S-714` | FCC 24-17 PDF (`docs.fcc.gov/public/attachments/FCC-24-17A1.pdf`, `pdftotext`) | `2026-12-23` | `9dd7da3d1c` | Full-text PDF |
| `S-715` | Twilio ConversationRelay Onboarding (`.../conversationrelay/onboarding`) | `2026-12-23T17:05:45Z` | `f962f19360` | Full-text |
| `S-716` | Twilio US SMS Pricing (`twilio.com/en-us/sms/pricing/us`) | `2026-12-23T17:03:16Z` | `f76094abde` | Full-text |
| `S-717` | Twilio ConversationRelay WS Messages (`.../websocket-messages`) | `2026-12-23T17:04:30Z` | `5b602d2efd` | Full-text |
| `S-718` | `VoiceAssistant-Eval` (`arxiv.org/abs/2509.22651`) | `2026-12-23T17:03:43Z` | `beffd5ab9d` | Abstract only |
| `S-719` | `Talking Turns` (`arxiv.org/html/2503.01174v1`) | `2026-12-23T17:03:44Z` | `8fcdd04bd2` | Full-text HTML |
| `S-720` | Twilio DialingPermissions API (`.../dialingpermissions-country-resource`) | `2026-12-23T17:03:26Z` | `bdb450ebb6` | Full-text |

---

## 5. Honestly Logged Blocked / Inaccessible Sources (No Bypass Attempted)

| Target URL | Reason / Error Code | Disposition |
| --- | --- | --- |
| `https://leginfo.legislature.ca.gov/faces/billNavClient.xhtml?bill_id=201720180SB1001` | `ROBOTS_DISALLOWED` (RFC 9309) | Replaced by FindLaw statutory mirror (`S-708`). |
| `https://law.justia.com/codes/california/2019/.../section-17941/` | `HTTP_403` (Cloudflare challenge) | Not bypassed; FindLaw (`S-708`) used instead. |
| `https://www.fcc.gov/document/fcc-makes-ai-generated-voices-robocalls-illegal` | `HTTP_403` (Akamai Access Denied) | Official PDF `docs.fcc.gov/public/attachments/FCC-24-17A1.pdf` fetched & parsed (`S-714`). |
| `https://www.federalregister.gov/documents/2024/09/10/2024-19028/...` | Redirected to `unblock.federalregister.gov` bot gate | Discarded; not cited. |
| `https://www.pib.gov.in/PressReleasePage.aspx?PRID=2190014` | `HTTP_403` (Akamai Access Denied) | DPDP Rules 2025 flagged as manual-verification gap. |
| `https://www.meity.gov.in/data-protection-framework` | `HTTP_403` (Akamai Access Denied) | DPDP Rules 2025 flagged as manual-verification gap. |
| `https://www.trai.gov.in/sites/default/files/PR_No.11of2025.pdf` | `NETWORK_ERROR` (`SSL: CERTIFICATE_VERIFY_FAILED`) | SSL verification NOT disabled; TRAI 2025 flagged as manual-verification gap. |
| `https://help.twilio.com/articles/1260803965530-...` | JS-rendered empty SPA (`0` chars extracted) | Replaced by live product page `S-710`; `$4/$44` vs older `$4.50/$46` discrepancy noted. |
| `https://twilio-voice-ai-hackathon.devpost.com/` + `twilio.com/en-us/blog/...` | Devpost `HTTP_403` (prior worker); candidate blog slugs `HTTP_404` | Not bypassed; `search_web` grounding confirmed Twilio blog *"Getting Started With Voice AI: Choosing Your Path on Twilio"* exists, but exact live slug was hidden behind redirect and not archived. |
