-- TRUNK 09: Neon Postgres Free Schema (Zero-PII, PgBouncer/Txn-Pool Ready)
-- Run via direct connection or startup advisory lock.

CREATE TABLE IF NOT EXISTS caller_state (
    caller_hash      TEXT PRIMARY KEY CHECK (caller_hash ~ '^[0-9a-f]{64}$'),
    call_count       SMALLINT NOT NULL DEFAULT 0 CHECK (call_count >= 0),
    current_node     TEXT NOT NULL DEFAULT 'C1_HOOK' CHECK (current_node IN (
        'C1_HOOK','C1_MISTAKEN_ID','C1_TIFFIN_CLUE','C1_TAPE_FRAGMENT','C1_CLIFFHANGER',
        'C2_RETURN_GREETING','C2_TRUST_CHECK','C2_TAPE_CLUE','C2_SUSPECT_CONFRONT','C2_LOCKER_HINT',
        'C3_VAULT_ENTRY','C3_FINAL_CHOICE','C3_ENDING_TRUTH','C3_ENDING_COVERUP','C3_ENDING_BETRAYAL','C3_ENDING_OTHER'
    )),
    trust_level      SMALLINT NOT NULL DEFAULT 20 CHECK (trust_level BETWEEN 0 AND 100),
    tension_level    SMALLINT NOT NULL DEFAULT 30 CHECK (tension_level BETWEEN 0 AND 100),
    unlocked_clues   TEXT[] NOT NULL DEFAULT '{}'
                     CHECK (unlocked_clues <@ ARRAY[
                         'CLUE_TIFFIN','CLUE_TAPE_NUM','CLUE_TIMETABLE','CLUE_CONDUCTOR'
                     ]::TEXT[]),
    choices_flags    JSONB NOT NULL DEFAULT '{}'::jsonb,
    rolling_summary  TEXT NOT NULL DEFAULT '' CHECK (char_length(rolling_summary) <= 400),
    ending_reached   TEXT CHECK (
        ending_reached IS NULL OR ending_reached IN (
            'ENDING_TRUTH','ENDING_COVERUP','ENDING_BETRAYAL'
        )
    ),
    preferred_lang   TEXT NOT NULL DEFAULT 'en-IN'
                     CHECK (preferred_lang IN ('en-IN','hi-IN','hinglish')),
    created_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    expires_at       TIMESTAMPTZ NOT NULL DEFAULT (now() + INTERVAL '30 days')
);

CREATE TABLE IF NOT EXISTS call_metrics (
    id                BIGSERIAL PRIMARY KEY,
    call_sid_hash     TEXT NOT NULL CHECK (call_sid_hash ~ '^[0-9a-f]{64}$'),
    caller_hash       TEXT CHECK (caller_hash IS NULL OR caller_hash ~ '^[0-9a-f]{64}$'),
    transport_mode    TEXT NOT NULL
                      CHECK (transport_mode IN ('conversation_relay','media_streams')),
    duration_sec      SMALLINT NOT NULL CHECK (duration_sec BETWEEN 0 AND 600),
    turns             SMALLINT NOT NULL CHECK (turns >= 0),
    p50_e2e_ms        INTEGER CHECK (p50_e2e_ms IS NULL OR p50_e2e_ms >= 0),
    p95_e2e_ms        INTEGER CHECK (p95_e2e_ms IS NULL OR p95_e2e_ms >= 0),
    interrupt_flushes SMALLINT NOT NULL DEFAULT 0 CHECK (interrupt_flushes >= 0),
    guardrail_blocks  SMALLINT NOT NULL DEFAULT 0 CHECK (guardrail_blocks >= 0),
    canary_tripwire   SMALLINT NOT NULL DEFAULT 0 CHECK (canary_tripwire >= 0),
    est_cost_usd      NUMERIC(10,6) NOT NULL DEFAULT 0 CHECK (est_cost_usd >= 0),
    ended_reason      TEXT NOT NULL CHECK (ended_reason IN (
        'normal','cap_240s','reset','error','circuit_break','maintenance','silence_timeout'
    )),
    created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    expires_at        TIMESTAMPTZ NOT NULL DEFAULT (now() + INTERVAL '30 days')
);

-- Atomic single-use JWT jti replay guard + applicationReconnect session binding
CREATE TABLE IF NOT EXISTS jwt_nonces (
    jti               UUID PRIMARY KEY,
    call_sid_hash     TEXT NOT NULL CHECK (call_sid_hash ~ '^[0-9a-f]{64}$'),
    session_id        TEXT NOT NULL,
    reconnect_count   SMALLINT NOT NULL DEFAULT 0 CHECK (reconnect_count BETWEEN 0 AND 5),
    claimed_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    expires_at        TIMESTAMPTZ NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_caller_state_expires_at ON caller_state (expires_at);
CREATE INDEX IF NOT EXISTS idx_call_metrics_expires_at ON call_metrics (expires_at);
CREATE INDEX IF NOT EXISTS idx_call_metrics_caller_created ON call_metrics (caller_hash, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_call_metrics_created_cost ON call_metrics (created_at) INCLUDE (est_cost_usd);
CREATE INDEX IF NOT EXISTS idx_jwt_nonces_expires_at ON jwt_nonces (expires_at);

