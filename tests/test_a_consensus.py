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
        source="local_fallback",
        is_fallback=True,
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
