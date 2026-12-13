"""Triage disposition follows the cluster's own claim; same-label dissent names what differed."""

from __future__ import annotations

from quorum.agent import _build_maintainer_triage_rows
from quorum.consensus import Decision, _dissent_note
from quorum.github_issues import GitHubIssue
from quorum.models import ConsensusResult


def _issue(n: int) -> GitHubIssue:
    return GitHubIssue(number=n, title=f"issue {n}", body="", labels=(), created_at="", url=f"https://x/{n}")


def _rec(claim_id: str, status: str, score: float, issues: list[int], reason: str | None = None) -> ConsensusResult:
    return ConsensusResult(call_index=0, claim_id=claim_id, cluster_name="tools_and_security", issue_numbers=issues,
                           prompt="p", agreement_score=score, status=status, disagreement_reason=reason)


def _row(records: list[ConsensusResult]) -> dict[str, str]:
    clusters = {"tools_and_security": [_issue(1141), _issue(1142)]}
    return _build_maintainer_triage_rows(clusters, records)[0]


def test_verified_cluster_with_split_issue_claim_is_triaged_not_hold():
    row = _row([
        _rec("cluster-tools_and_security", "VERIFIED", 0.96, [1141, 1142]),
        _rec("issue-1141", "UNVERIFIED", 0.40, [1141], reason="miner decision split"),
    ])
    assert row["disposition"].startswith("TRIAGED (VERIFIED, score=0.96")
    assert "Ready for targeted fix PR" in row["disposition"]
    assert "Split, held for review: #1141" in row["disposition"]


def test_unverified_cluster_claim_is_hold():
    row = _row([_rec("cluster-tools_and_security", "UNVERIFIED", 0.50, [1141, 1142], reason="miner decision split")])
    assert row["disposition"].startswith("HOLD — miner decision split")


def test_timeout_and_fallback_are_not_ready():
    assert _row([_rec("cluster-tools_and_security", "TIMEOUT", 0.0, [1141])])["disposition"].startswith("QUEUED")
    fb = _row([_rec("cluster-tools_and_security", "FALLBACK", 0.80, [1141])])["disposition"]
    assert fb.startswith("TRIAGED (FALLBACK") and "Ready for targeted fix PR" not in fb


def test_same_label_dissent_names_the_differing_field_not_the_label_twice():
    medoid = Decision(label="tools_and_security", issues=frozenset({1141, 1142}), summary="s", priority="P1")
    same = Decision(label="tools_and_security", issues=frozenset({1141}), summary="s", priority="P2")
    note = _dissent_note("m2", same, medoid)
    assert "tools_and_security" not in note
    assert "cited [1141] vs [1141, 1142]" in note and "priority P2 vs P1" in note
    other = Decision(label="docs_and_dx", issues=frozenset({1141}), summary="s")
    assert _dissent_note("m3", other, medoid) == "m3=docs_and_dx"
    assert _dissent_note("m1", None, medoid) == "m1=no decision"
