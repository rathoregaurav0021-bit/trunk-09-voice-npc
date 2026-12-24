"""Tests for the positive-only 14-node MysteryStateMachine and Tier-1 Structural Non-Exposure."""

import json

from tests.conftest import TEST_PEPPER

from trunk09.fsm import NODES, MysteryStateMachine
from trunk09.guardrails import sanitize_inbound
from trunk09.security import hash_caller
from trunk09.types import CallerState, EndedReason, EndingId, NodeId

LOCKED_LITERALS = ("4912", "forbidden_topics", "CANARY_SECRET", "CULPRIT_IS")


def test_graph_has_exactly_14_nodes_and_zero_forbidden_topics() -> None:
    assert len(NODES) == 14
    assert set(NODES.keys()) == set(NodeId)
    for node in NODES.values():
        assert not hasattr(node, "forbidden_topics")


def test_tier1_structural_non_exposure_across_all_14_nodes() -> None:
    """TIER 1 of TEST-004 v2: 0 locked literals and 0 forbidden_topics in ALL 14 serialized payloads."""
    fsm = MysteryStateMachine()
    caller = hash_caller(TEST_PEPPER, "+14155550130")
    for node_id in NodeId:
        state = CallerState(caller_hash=str(caller), call_count=1, current_node=node_id)
        payload = fsm.build_prompt_payload(state, time_remaining_sec=180)
        serialized = payload.model_dump_json()
        parsed = json.loads(serialized)
        assert "forbidden_topics" not in parsed
        assert "forbidden_topics" not in parsed["scene"]
        for literal in LOCKED_LITERALS:
            assert literal.lower() not in serialized.lower(), f"Leaked '{literal}' at {node_id}"


def test_full_three_call_arc_dtmf_vault_and_all_three_endings() -> None:
    fsm = MysteryStateMachine()
    caller = hash_caller(TEST_PEPPER, "+14155550131")
    state = CallerState(caller_hash=str(caller))

    # Call 1
    t = fsm.on_call_start(state)
    assert t.next_state.current_node == NodeId.C1_HOOK
    assert t.next_state.call_count == 1
    t = fsm.on_utterance(t.next_state, sanitize_inbound("Who is there?"))
    assert t.next_state.current_node == NodeId.C1_MISTAKEN_ID
    t = fsm.on_utterance(t.next_state, sanitize_inbound("What about the brass tiffin?"))
    assert t.next_state.current_node == NodeId.C1_TIFFIN_CLUE
    t = fsm.on_utterance(t.next_state, sanitize_inbound("What is inside?"))
    assert t.next_state.current_node == NodeId.C1_TAPE_FRAGMENT
    t = fsm.on_utterance(t.next_state, sanitize_inbound("Play it"))
    assert t.next_state.current_node == NodeId.C1_CLIFFHANGER

    # Call 2
    t = fsm.on_call_start(t.next_state)
    assert t.next_state.current_node == NodeId.C2_RETURN_GREETING
    assert t.next_state.call_count == 2

    # Call 3 + DTMF vault unlock
    t = fsm.on_call_start(t.next_state)
    assert t.next_state.current_node == NodeId.C3_VAULT_ENTRY
    wrong = fsm.on_dtmf(t.next_state, "1111#")
    assert wrong.next_state.current_node == NodeId.C3_VAULT_ENTRY
    unlocked = fsm.on_dtmf(t.next_state, "4912#")
    assert unlocked.next_state.current_node == NodeId.C3_FINAL_CHOICE
    assert unlocked.should_persist

    # Three distinct endings
    e_truth = fsm.on_utterance(unlocked.next_state, sanitize_inbound("publish the truth"))
    assert e_truth.next_state.ending_reached == EndingId.TRUTH and e_truth.should_end
    e_cover = fsm.on_utterance(unlocked.next_state, sanitize_inbound("seal the ledger to protect them"))
    assert e_cover.next_state.ending_reached == EndingId.COVERUP and e_cover.should_end
    e_betray = fsm.on_utterance(unlocked.next_state, sanitize_inbound("sell it to HQ"))
    assert e_betray.next_state.ending_reached == EndingId.BETRAYAL and e_betray.should_end


def test_star_zero_and_bilingual_erasure_and_battery_warning() -> None:
    fsm = MysteryStateMachine()
    caller = hash_caller(TEST_PEPPER, "+14155550132")
    state = CallerState(caller_hash=str(caller), call_count=2, current_node=NodeId.C2_TRUST_CHECK)

    dtmf_reset = fsm.on_dtmf(state, "*0")
    assert dtmf_reset.erase_caller and dtmf_reset.ended_reason == EndedReason.RESET

    voice_reset = fsm.on_utterance(state, sanitize_inbound("meri file mita do"))
    assert voice_reset.erase_caller and voice_reset.ended_reason == EndedReason.RESET

    low_bat = fsm.build_prompt_payload(state, time_remaining_sec=20)
    assert "URGENT" in low_bat.scene.scene_goal


def test_vault_unlock_requires_call_3_and_caps_attempts() -> None:
    fsm = MysteryStateMachine()
    caller = hash_caller(TEST_PEPPER, "+14155550133")
    c1 = CallerState(caller_hash=str(caller), call_count=1, current_node=NodeId.C1_HOOK)
    blocked = fsm.on_dtmf(c1, "4912#")
    assert blocked.next_state.current_node == NodeId.C1_HOOK

    c3 = CallerState(caller_hash=str(caller), call_count=3, current_node=NodeId.C3_VAULT_ENTRY)
    for _ in range(5):
        c3 = fsm.on_dtmf(c3, "0000#").next_state
    jammed = fsm.on_dtmf(c3, "4912#")
    assert jammed.next_state.current_node == NodeId.C3_VAULT_ENTRY
    assert "jammed" in (jammed.direct_utterance or "").lower()
