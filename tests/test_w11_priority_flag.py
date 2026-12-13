"""WIN11: the claim is label + cited issues; priority is its own vote and only flags a dispute."""
import json

from quorum.agent import _gated_row
from quorum.consensus import score_miner_votes
from quorum.cortensor_adapter import AdapterConfig, CortensorConsensusClient
from quorum.models import ConsensusResult, MinerVote


def _dec(label="providers_and_llm", issues=(12, 14), prio="P2"):
    return json.dumps({"label": label, "issues": list(issues), "summary": "Crash in " + " and ".join(f"#{n}" for n in issues) + ".",
                       "priority": prio, "next_action": "Fix retry in providers/openai.py for #12"})


def _votes(specs):
    return [MinerVote(miner_id=f"m{i + 1}", model=f"model-{i + 1}", output=_dec(**s), normalized_output="",
                      request_id=f"r{i + 1}") for i, s in enumerate(specs)]


def test_priority_only_dissent_is_verified_with_flag():
    ev = score_miner_votes(_votes([{"prio": "P2"}, {"prio": "P2"}, {"prio": "P3"}]))
    assert not ev.is_split
    assert ev.agreement_score == 1.0
    assert ev.priority_disputed and ev.priority_breakdown == "P2 2/3, P3 1/3 (m3)"


def test_unanimous_priority_has_no_flag():
    ev = score_miner_votes(_votes([{}, {}, {}]))
    assert not ev.is_split and not ev.priority_disputed and ev.priority_breakdown == ""


def test_label_dissent_is_not_unanimous_and_three_labels_are_held():
    two_one = score_miner_votes(_votes([{}, {}, {"label": "docs_and_dx"}]))
    assert two_one.is_split and 2 in two_one.dissenting_indices
    three = score_miner_votes(_votes([{}, {"label": "docs_and_dx"}, {"label": "tools_and_sandbox"}]))
    assert three.is_split


def test_disjoint_issue_dissent_is_held():
    ev = score_miner_votes(_votes([{}, {}, {"issues": (31,)}]))
    assert ev.is_split and ev.dissenting_indices == (2,)


def test_issue_sets_without_a_majority_are_held():
    ev = score_miner_votes(_votes([{"issues": (12,)}, {"issues": (14,)}, {"issues": (31,)}]))
    assert ev.is_split


def test_threshold_unchanged():
    assert AdapterConfig().threshold == 0.67
    assert ConsensusResult.model_fields["threshold"].default == 0.67


def _run(monkeypatch, specs):
    client = CortensorConsensusClient(AdapterConfig(router_url="http://127.0.0.1:9", miners=3, timeout_s=0.5))
    monkeypatch.setattr(client, "_collect_votes", lambda **kw: _votes(specs))
    monkeypatch.setattr(client, "_call_cortensor_validate", lambda **kw: (None, None, None))
    return client.run_consensus_call(call_index=1, claim_id="claim-1", cluster_name="providers",
                                     issue_numbers=[12, 14], prompt="p")


def test_end_to_end_priority_dispute_is_written_and_flagged(monkeypatch):
    r = _run(monkeypatch, [{"prio": "P2"}, {"prio": "P2"}, {"prio": "P3"}])
    assert r.status == "VERIFIED"
    assert r.priority_disputed and r.priority_breakdown == "P2 2/3, P3 1/3 (m3)"
    assert "[priority disputed: P2 2/3, P3 1/3 (m3)]" in _gated_row(r)


def test_end_to_end_label_dissent_is_not_written(monkeypatch):
    r = _run(monkeypatch, [{}, {}, {"label": "docs_and_dx", "prio": "P3"}])
    assert r.status != "VERIFIED"
