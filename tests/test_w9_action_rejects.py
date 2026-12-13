"""WIN9: the models see whole issue bodies, and a next action that restates the summary, is a bare
path, or says "no action" while the issues name a file is rejected and retried, never shipped."""

from __future__ import annotations

from quorum.agent import ACTION_RETRY_ATTEMPTS, _build_claim_tasks, _build_maintainer_triage_rows, _priority_from_evidence
from quorum.consensus import ISSUE_BODY_CAP, action_rejection_reason, issue_body_text
from quorum.github_issues import GitHubIssue, cluster_issues, fetch_issues

SUMMARY = "Config loading in base/config/runtime/profile.py drops the profile overrides from #1075."
NAMES = ["base/config/runtime/profile.py", "AgentProfileConfig"]


def _issue(number: int, title: str, body: str) -> GitHubIssue:
    return GitHubIssue(number=number, title=title, body=body, labels=(), created_at="2026-12-01T00:00:00Z",
                       url=f"https://github.com/openminion/openminion/issues/{number}")


def test_rejects_an_action_that_restates_the_summary():
    restated = "Config loading in base/config/runtime/profile.py drops profile overrides (#1075)."
    assert action_rejection_reason(restated, summaries=[SUMMARY], names=NAMES) == "restates the cluster summary"


def test_rejects_a_bare_path():
    for bare in ("base/config/runtime/profile.py", "`AgentProfileConfig`", "#1075", "base/config/runtime/profile.py #1075"):
        assert action_rejection_reason(bare, summaries=[SUMMARY], names=NAMES) == "a bare path or name with no step to take"


def test_rejects_no_action_when_the_issues_name_a_file():
    for lazy in ("No action needed for now.", "None required; the behaviour is expected.", "N/A"):
        assert action_rejection_reason(lazy, summaries=[SUMMARY], names=NAMES).startswith("says no action")


def test_rejects_an_empty_action():
    assert action_rejection_reason("   ", summaries=[SUMMARY], names=NAMES) == "empty"


def test_accepts_a_real_step():
    step = "Merge the profile dict into AgentProfileConfig before validate() in base/config/runtime/profile.py"
    assert action_rejection_reason(step, summaries=[SUMMARY], names=NAMES) == ""


def test_rejected_vote_is_retried_and_a_real_step_replaces_it():
    issues, _ = fetch_issues(repo="openminion/openminion", limit=30, offline=True)
    clusters = cluster_issues(issues)
    cname, items = next((c, i) for c, i in clusters.items() if c == "providers_and_llm")
    answers = iter(["No action needed.", "Guard ClosureJudgment.final_answer against None"])
    calls = []

    def retry(c, its, names):
        calls.append(c)
        return (next(answers), "m-test") if c == cname else ("", "")

    rows = {r["cluster"]: r["action"] for r in _build_maintainer_triage_rows(clusters, [], action_retry=retry)}
    assert calls.count(cname) == 2 and "retry by m-test" in rows[cname]
    assert "ClosureJudgment.final_answer" in rows[cname] and ACTION_RETRY_ATTEMPTS >= 2


def test_cluster_prompt_carries_the_full_issue_body():
    tail = "TAILMARKER in quorum_tail_func()"
    body = ("Steps to reproduce: " + "word " * 300 + tail)
    big = "x" * (ISSUE_BODY_CAP * 2)
    clusters = {"memory_and_runtime": [_issue(1, "Runner crash", body), _issue(2, "Huge log", big)]}
    prompts = " ".join(str(t) for t in _build_claim_tasks(clusters))
    assert tail in prompts  # well past the old 160-char excerpt
    assert len(issue_body_text(big)) <= ISSUE_BODY_CAP + 10 and big not in prompts


def test_headline_fixture_clusters_get_more_than_one_priority():
    issues, _ = fetch_issues(repo="openminion/openminion", limit=30, offline=True)
    levels = {c: _priority_from_evidence(c, items)[0] for c, items in cluster_issues(issues).items()}
    assert len(set(levels.values())) >= 2, levels
