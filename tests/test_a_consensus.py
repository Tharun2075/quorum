"""Fix 1: an issue-ID set mismatch between agreeing miners is a split."""

from __future__ import annotations

import json
from pathlib import Path

from quorum.consensus import normalize_text, score_miner_votes
from quorum.cortensor_adapter import replay_consensus_record
from quorum.models import MinerVote

_REAL_CALL1 = Path(__file__).resolve().parents[1] / "evidence" / "fixtures" / "call1_real_votes.json"


def _vote(miner: str, text: str) -> MinerVote:
    return MinerVote(
        miner_id=miner,
        model="m",
        output=text,
        normalized_output=normalize_text(text),
        request_id=f"req-{miner}",
        source="local_standin",
        is_standin=True,
    )


def test_fix1_uninjected_issue_id_omission_is_split():
    votes = [
        _vote("m1", "The providers cluster covers issues #1089, #1087, #1081, #1075 and #1074."),
        _vote("m2", "The providers and LLM subsystem is affected by issues #1089, #1087, #1081, #1075, and #1074."),
        _vote("m3", "The providers cluster affects the LLM subsystem with issues #1081, #1087, #1075, and #1074."),
    ]
    ev = score_miner_votes(votes)
    assert ev.is_split
    assert ev.disagreement_reason == "issue-ID set mismatch: m3 omitted #1089"


def test_fix1_same_issue_ids_still_agree():
    votes = [
        _vote("m1", "Issues #1087 and #1081 both concern provider decoding bugs."),
        _vote("m2", "Provider decoding bugs are tracked in #1081 and #1087."),
        _vote("m3", "#1087 and #1081 are provider decoding bugs."),
    ]
    assert not score_miner_votes(votes).is_split


def test_fix1_real_call1_answer_replays_unverified():
    record = json.loads(_REAL_CALL1.read_text(encoding="utf-8"))
    record.pop("_note", None)
    assert record["status"] == "FALLBACK"  # what the baseline let through
    replayed = replay_consensus_record(record)
    assert replayed.status == "UNVERIFIED"
    assert "local-fallback-m3 omitted #1089" in (replayed.disagreement_reason or "")


# --- voted priority + next action (Decision fields) ---

def _dec_json(label="providers_and_llm", issues=(12, 14), prio="P1", action="Fix retry in providers/openai.py for #12"):
    import json as _json
    return _json.dumps({"label": label, "issues": list(issues), "summary": "Crash in #12 and #14.",
                        "priority": prio, "next_action": action})


def test_parse_decision_reads_priority_and_next_action():
    from quorum.consensus import parse_decision
    d = parse_decision(_dec_json(prio="p1 - crash"))
    assert d is not None and d.priority == "P1"
    assert "providers/openai.py" in d.next_action
    # older miners without the new fields still parse
    old = parse_decision('{"label": "docs_and_dx", "issues": [3], "summary": "Docs gap #3."}')
    assert old is not None and old.priority == "" and old.next_action == ""


def test_next_action_citing_foreign_issue_is_dropped():
    from quorum.consensus import parse_decision
    d = parse_decision(_dec_json(action="Close #999 as duplicate"))
    assert d is not None and d.next_action == ""


def test_priority_is_not_part_of_claim_similarity():
    from quorum.consensus import parse_decision, decision_similarity
    a = parse_decision(_dec_json(prio="P1"))
    b = parse_decision(_dec_json(prio="P3"))
    same = parse_decision(_dec_json(prio="P1", action="Fix retry in providers/openai.py for #12 now"))
    assert decision_similarity(a, same) >= 0.9
    assert decision_similarity(a, b) == 1.0


def test_next_action_overlap_counts_in_similarity():
    from quorum.consensus import parse_decision, decision_similarity
    a = parse_decision(_dec_json(action="Fix retry loop in providers/openai.py"))
    b = parse_decision(_dec_json(action="Update the badge colours in README.md"))
    c = parse_decision(_dec_json(action="Fix retry loop in providers/openai.py"))
    assert decision_similarity(a, c) == 1.0
    assert decision_similarity(a, b) < decision_similarity(a, c)


def test_priority_vote_two_of_three_and_dissent():
    from quorum.consensus import score_miner_votes
    from quorum.models import MinerVote
    votes = [
        MinerVote(miner_id=f"m{i}", model="t", output=_dec_json(prio=p), normalized_output="", request_id=f"r{i}")
        for i, p in enumerate(["P1", "P1", "P3"])
    ]
    ev = score_miner_votes(votes, threshold=0.67)
    assert ev.agreed_priority == "P1"
    assert ev.dissenting_indices == ()
    assert ev.priority_disputed
    assert ev.priority_breakdown == "P1 2/3, P3 1/3 (m2)"
    assert not ev.is_split
    assert "providers/openai.py" in ev.agreed_action
