# Privacy & Data Handling Policy — *TRUNK 09*

- **No Raw Audio Recordings**: *TRUNK 09* does not record, persist, or archive caller voice audio.
- **No Raw Phone Numbers or Call IDs**: Inbound `From` numbers and `CallSid` identifiers are converted immediately in memory to `HMAC-SHA256(CALLER_HMAC_PEPPER, value)` hex digests before touching memory maps, database rows, or logs.
- **Zero Transcript Logging**: Structured logs (`src/trunk09/telemetry.py`) use a strict field allowlist that drops caller transcripts, LLM responses, phone numbers, JWTs, and API keys.
- **Upfront Disclosure**: Every call begins with a brief disclosure (*"Interactive AI mystery — no raw audio recorded. Press star zero anytime to erase."*).
- **Instant Erasure**: Callers can permanently delete their story state row at any time by pressing **`*0`** or saying *"delete my file"*, *"forget me"*, *"meri file mita do"*, or *"mera record hata do"*.
- **30-Day Retention TTL**: Inactive caller state and metrics rows expire automatically after 30 days and are purged in bounded batches via `scripts/purge_expired.py`.
- **No Outbound Dialing or SMS**: Outbound calling APIs are unused and should remain disabled via Twilio `DialingPermissions`.

