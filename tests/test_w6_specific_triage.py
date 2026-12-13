"""Triage must be specific: vague next actions are rejected, cluster prompts carry issue text,
and priority quotes the issue words it rests on."""

from __future__ import annotations

import json

from quorum.agent import _build_claim_tasks, _build_maintainer_triage_rows
from quorum.consensus import is_specific_action, parse_decision
from quorum.github_issues import cluster_issues, fetch_issues


def _decision(action: str) -> str:
    return json.dumps({"label": "providers_and_llm", "issues": [1068], "summary": "Crash in #1068.",
                       "priority": "P1", "next_action": action})


def _clusters():
    issues, _ = fetch_issues(repo="openminion/openminion", limit=30, offline=True)
    return cluster_issues(issues)


def test_parse_decision_rejects_vague_next_action():
    for vague in ("Investigate and fix the bug", "Fix the provider crash in the LLM module", "Review the docs"):
        assert parse_decision(_decision(vague)).next_action == ""


def test_parse_decision_keeps_action_naming_path_function_or_command():
    for specific in ("Patch openminion/modules/llm/providers/base.py", "Make resolve_tool() reject typos",
                     "Validate forced_tools at construction", "run pytest -k test_issue_1131"):
        assert parse_decision(_decision(specific)).next_action == specific
    assert not is_specific_action("e.g. look into it")


def test_cluster_prompts_carry_issue_body_excerpts():
    clusters = _clusters()
    tasks = [t for t in _build_claim_tasks(clusters) if t["claim_id"].startswith("cluster-")]
    for t in tasks:
        assert "from these reports:" in t["prompt"]
    providers = next(t for t in tasks if t["cluster_name"] == "providers_and_llm")
    first = clusters["providers_and_llm"][0]
    assert " ".join(first.body.split())[:40] in providers["prompt"]


def test_priority_rests_on_quoted_issue_evidence_and_varies():
    rows = {r["cluster"]: r["priority"] for r in _build_maintainer_triage_rows(_clusters(), [])}
    assert rows["providers_and_llm"].startswith("P1") and "#1068 says 'crash'" in rows["providers_and_llm"]
    assert rows["memory_and_runtime"].startswith("P2") and "#1046" in rows["memory_and_runtime"]
    assert rows["docs_and_dx"].startswith("P3")
    assert len({p[:2] for p in rows.values()}) == 3


def test_triage_action_never_uses_a_vague_summary():
    clusters = _clusters()
    rows = _build_maintainer_triage_rows(clusters, [], {"cli_and_doctor": {"recommended_action": "Fix the CLI bugs"},
                                                         "config_and_storage": {"recommended_action": "Validate AgentProfileConfig in base/config/runtime/profile.py"}})
    by = {r["cluster"]: r["action"] for r in rows}
    assert by["cli_and_doctor"].startswith("No grounded action")
    assert by["config_and_storage"].endswith("Validate AgentProfileConfig in base/config/runtime/profile.py")
