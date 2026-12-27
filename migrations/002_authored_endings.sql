-- Upgrade caller_state.current_node CHECK constraint for distinct authored endings.
-- Idempotent: safe to re-run on fresh or previously upgraded Neon Postgres databases.

UPDATE caller_state
SET current_node = CASE
    WHEN ending_reached = 'ENDING_BETRAYAL' THEN 'C3_ENDING_BETRAYAL'
    ELSE 'C3_ENDING_COVERUP'
END
WHERE current_node = 'C3_ENDING_OTHER';

ALTER TABLE caller_state DROP CONSTRAINT IF EXISTS caller_state_current_node_check;
ALTER TABLE caller_state
    ADD CONSTRAINT caller_state_current_node_check CHECK (current_node IN (
        'C1_HOOK','C1_MISTAKEN_ID','C1_TIFFIN_CLUE','C1_TAPE_FRAGMENT','C1_CLIFFHANGER',
        'C2_RETURN_GREETING','C2_TRUST_CHECK','C2_TAPE_CLUE','C2_SUSPECT_CONFRONT','C2_LOCKER_HINT',
        'C3_VAULT_ENTRY','C3_FINAL_CHOICE','C3_ENDING_TRUTH','C3_ENDING_COVERUP','C3_ENDING_BETRAYAL'
    ));
