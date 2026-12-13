"""WIN7: next actions must name something from the cluster's own issues, and priority comes
from the written evidence rule, so two different clusters get different priorities."""

from __future__ import annotations

from quorum.agent import ACTION_RETRY_ATTEMPTS, _build_maintainer_triage_rows, _priority_from_evidence
from quorum.consensus import grounded_in
from quorum.github_issues import GitHubIssue, cluster_issues, fetch_issues


def _issue(number: int, title: str, body: str) -> GitHubIssue:
    return GitHubIssue(number=number, title=title, body=body, labels=(), created_at="2026-12-01T00:00:00Z",
                       url=f"https://github.com/openminion/openminion/issues/{number}")


def test_crash_cluster_with_repro_outranks_docs_cluster():
    crash = [_issue(1, "Runner crash on resume", "Steps to reproduce: run it twice. Traceback: KeyError in resume()."),
             _issue(2, "Data loss after restart", "The saved state is silently dropped.")]
    docs = [_issue(3, "Typo in README", "The quickstart page has a typo.")]
    hi, hi_score, hi_reasons = _priority_from_evidence("memory_and_runtime", crash)
    lo, lo_score, lo_reasons = _priority_from_evidence("docs_and_dx", docs)
    assert (hi, lo) == ("P1", "P3") and hi_score > lo_score
    assert any("crash" in r for r in hi_reasons) and any("docs" in r for r in lo_reasons)


def test_grounding_needs_a_name_from_the_issue_text():
    text = "AgentProfileConfig ignores base/config/runtime/profile.py overrides"
    assert grounded_in("Validate AgentProfileConfig in base/config/runtime/profile.py", text, {1075})
    assert grounded_in("Fix #1075 first", text, {1075}) == "#1075"
    assert grounded_in("Fix #1080 first", text, {1075}) == ""
    assert grounded_in("Strip the BOM in load_config()", text, {1075}) == ""
    assert grounded_in("Review the model config", text, {1075}) == ""


def test_ungrounded_action_is_retried_then_labelled():
    issues, _ = fetch_issues(repo="openminion/openminion", limit=30, offline=True)
    clusters = cluster_issues(issues)
    calls = []

    def retry(cname, items, names):
        calls.append(cname)
        return ("Guard ClosureJudgment.final_answer against None", "m3") if cname == "providers_and_llm" else ("", "")

    rows = {r["cluster"]: r["action"] for r in _build_maintainer_triage_rows(clusters, [], action_retry=retry)}
    # The grounded answer is taken on its first try; every other cluster uses all its attempts.
    assert calls.count("providers_and_llm") == 1
    assert all(calls.count(c) == ACTION_RETRY_ATTEMPTS for c in clusters if c != "providers_and_llm")
    assert "ClosureJudgment.final_answer" in rows["providers_and_llm"]
    assert rows["docs_and_dx"].startswith("No grounded action")
    assert f"(retried {ACTION_RETRY_ATTEMPTS} times)" in rows["docs_and_dx"]
