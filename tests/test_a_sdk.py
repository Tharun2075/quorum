"""SDK wiring: parent turn -> Handoff -> cluster_worker per cluster, gated digest writes, SDK resume.

The model turn itself is faked (no LLM in CI); everything around it is the real
OpenMinion 0.1.26 Agent / Handoff / PolicyCtl / ToolRegistry path.
"""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
from openminion.modules.tool.base import ToolExecutionContext
from openminion.modules.tool.contracts.provider_types import ProviderToolCall

import quorum.agent as qagent
from quorum.agent import resume_digest, run_digest
from quorum.cortensor_adapter import AdapterConfig
from quorum.github_issues import cluster_issues, fetch_issues
from quorum.models import IssueClusterSummary
from test_quorum import _CortensorContractHandler, _start_server


@pytest.fixture()
def fake_turns(monkeypatch: pytest.MonkeyPatch) -> list[dict[str, Any]]:
    """Fake only the model turn: the coordinator calls its real Handoff target, the worker returns a summary."""
    calls: list[dict[str, Any]] = []

    def fake_run(self: Any, message: Any, **kwargs: Any) -> Any:
        calls.append({"agent": self.name, "message": str(message), **kwargs})
        if self.name == "cluster_worker":
            cname = str(message).split("Cluster ", 1)[1].split(":", 1)[0]
            out = IssueClusterSummary(
                cluster_name=cname,
                issue_numbers=[1],
                headline=f"{cname} headline from worker",
                key_theme=f"{cname} theme",
                recommended_action=f"Worker action for {cname}",
            )
            return SimpleNamespace(output=out, run_id=f"child-{len(calls)}", text=out.model_dump_json())
        if self.name == "quorum_gate":
            # The model's tool call, executed by the runtime registry exactly as inside a real turn.
            idx = int(str(message).split("call_index=", 1)[1].split(" ", 1)[0])
            claim_id = str(message).split("claim_id=", 1)[1].rstrip(".")
            self._runtime.tools.execute_calls(
                [ProviderToolCall(id=f"model-call-{idx}", name="quorum_consensus_call",
                                  arguments={"call_index": idx, "claim_id": claim_id})],
                context=ToolExecutionContext(channel="console", target="quorum",
                                             session_id=kwargs.get("session_id"),
                                             tool_registry=self._runtime.tools),
            )
        if self.handoffs:
            self.handoffs[0].target.run(message)
        return SimpleNamespace(
            output=None,
            run_id=f"parent-{len(calls)}",
            session_id=kwargs.get("session_id"),
            thread_id="t-1",
            run_state="completed",
            text="done",
        )

    monkeypatch.setattr(qagent.Agent, "run", fake_run)
    return calls


def _run(tmp_path: Path, router_url: str, **kw: Any) -> dict[str, Any]:
    return run_digest(
        repo="openminion/openminion",
        out_dir=tmp_path,
        adapter_config=AdapterConfig(router_url=router_url, miners=3, timeout_s=5.0),
        approval_mode="deny",
        min_claims=3,
        offline_issues=True,
        **kw,
    )


def test_a_handoff_dispatched_for_every_cluster(tmp_path: Path, fake_turns: list[dict[str, Any]]) -> None:
    srv, router_url = _start_server(_CortensorContractHandler)
    try:
        res = _run(tmp_path, router_url, run_sdk_turn=True)
    finally:
        srv.shutdown()
        srv.server_close()
    issues, _ = fetch_issues("openminion/openminion", limit=30, offline=True)
    clusters = cluster_issues(issues)
    events = json.loads((tmp_path / "sdk_events.json").read_text(encoding="utf-8"))["events"]
    dispatched = [e for e in events if e["event"] == "handoff.dispatched"]
    assert sorted(e["cluster"] for e in dispatched) == sorted(clusters)
    assert len([e for e in events if e["event"] == "session.turn" and "cluster" in e]) == len(clusters)
    assert [c["agent"] for c in fake_turns].count("quorum_coordinator") == len(clusters)
    digest = Path(res["digest_md"]).read_text(encoding="utf-8")
    assert "targeted unit regression tests" not in digest
    for cname in clusters:
        assert f"Worker action for {cname}" in digest
    assert res["sdk_summary"]["handoffs_dispatched"] == len(clusters)


def test_a_digest_write_denied_leaves_no_digest(tmp_path: Path) -> None:
    srv, router_url = _start_server(_CortensorContractHandler)
    try:
        res = _run(tmp_path, router_url, run_sdk_turn=False, digest_approval="deny")
    finally:
        srv.shutdown()
        srv.server_close()
    assert not (tmp_path / "digest.md").exists()
    assert not (tmp_path / "workbench.html").exists()
    # action_retries.json goes through the same gate whenever a next_action was retried.
    written = res["digest_written"]
    assert {"digest.md", "digest.json", "workbench.html"} <= set(written)
    assert set(written) <= {"digest.md", "digest.json", "workbench.html", "action_retries.json"}
    assert not any(written.values())
    events = json.loads((tmp_path / "sdk_events.json").read_text(encoding="utf-8"))["events"]
    denied = [e for e in events if e["event"] == "digest.write_denied"]
    names = {e["filename"] for e in denied}
    assert {"digest.md", "digest.json", "workbench.html"} <= names
    assert names <= {"digest.md", "digest.json", "workbench.html", "action_retries.json"}
    assert all(e["file_written"] is False for e in denied)


def test_a_digest_write_allowed_goes_through_gate(tmp_path: Path) -> None:
    srv, router_url = _start_server(_CortensorContractHandler)
    try:
        res = _run(tmp_path, router_url, run_sdk_turn=False)
    finally:
        srv.shutdown()
        srv.server_close()
    assert (tmp_path / "digest.md").exists()
    events = json.loads((tmp_path / "sdk_events.json").read_text(encoding="utf-8"))["events"]
    allowed = [e for e in events if e["event"] == "digest.write_allowed"]
    names = {e["filename"] for e in allowed}
    assert {"digest.md", "digest.json", "workbench.html"} <= names
    assert names <= {"digest.md", "digest.json", "workbench.html", "action_retries.json"}
    assert all(e["initial_policy_decision"] == "REQUIRE_CONFIRM" and e["grant_id"] for e in allowed)
    assert res["digest_written"]["digest.md"] is True


def test_a_resume_goes_through_sdk_session(tmp_path: Path, fake_turns: list[dict[str, Any]]) -> None:
    srv, router_url = _start_server(_CortensorContractHandler)
    try:
        first = _run(tmp_path, router_url, run_sdk_turn=False, stop_after=1, session_id="sess-a")
        assert first["status"] == "paused"
        cfg = AdapterConfig(router_url=router_url, miners=3, timeout_s=5.0)
        no_turn = resume_digest(session_id="sess-a", out_dir=tmp_path, adapter_config=cfg, offline_issues=True)
        assert no_turn["sdk_session_restored"] is False
        res = resume_digest(
            session_id="sess-a", out_dir=tmp_path, adapter_config=cfg, offline_issues=True, run_sdk_turn=True
        )
    finally:
        srv.shutdown()
        srv.server_close()
    parent_calls = [c for c in fake_turns if c["agent"] == "quorum_coordinator"]
    assert parent_calls and all(c["resume"] is True and c["session_id"] == "sess-a" for c in parent_calls)
    assert res["sdk_session_restored"] is True


def test_think_off_only_for_qwen3(monkeypatch):
    from quorum.agent import _think_off

    monkeypatch.setenv("QUORUM_LOCAL_MODEL", "mlx-community/Qwen3-8B-4bit")
    assert _think_off() == " /no_think"
    monkeypatch.setenv("QUORUM_LOCAL_MODEL", "mlx-community/gemma-4-e4b-it-8bit")
    assert _think_off() == ""


def test_w11_gate_agent_turn_calls_consensus_tool(tmp_path: Path, fake_turns: list[dict[str, Any]]) -> None:
    srv, router_url = _start_server(_CortensorContractHandler)
    try:
        _run(tmp_path, router_url, run_sdk_turn=True)
    finally:
        srv.shutdown()
        srv.server_close()
    payload = json.loads((tmp_path / "sdk_events.json").read_text(encoding="utf-8"))
    events = payload["events"]
    gate_turns = {e["claim_id"]: e["run_id"] for e in events
                  if e["event"] == "session.turn" and e.get("agent") == "quorum_gate"}
    via_turn = [e for e in events if e["event"] == "tool.executed"
                and e.get("tool_name") == "quorum_consensus_call" and e.get("via") == "agent_turn"]
    assert len(via_turn) >= 3
    for e in via_turn:
        assert e["run_id"] and e["run_id"] == gate_turns[e["claim_id"]]
    assert not [e for e in events if e["event"] == "consensus.parent_direct"]
    assert payload["summary"]["consensus_calls_via_agent_turn"] == len(via_turn)


def test_w11_consensus_tool_refuses_unplanned_or_mismatched_call(tmp_path: Path) -> None:
    from quorum.tools import build_quorum_tools

    planned = {1: {"claim_id": "c-1", "cluster_name": "x", "prompt": "p", "issue_numbers": [1]}}
    _, quorum_tool, _ = build_quorum_tools(
        adapter_config=AdapterConfig(router_url="http://127.0.0.1:9", miners=3, timeout_s=1.0),
        output_dir=tmp_path, offline_issues=True, planned_calls=planned, result_sink={},
    )
    with pytest.raises(ValueError):
        quorum_tool(call_index=2, claim_id="c-2")
    with pytest.raises(ValueError):
        quorum_tool(call_index=1, claim_id="c-9")
