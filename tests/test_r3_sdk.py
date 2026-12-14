"""R3/S2: claim summary through Agent(output_type=IssueClusterSummary, approval_callback=...).

Only the model is faked: APIRuntime.run_turn is replaced by a scripted model that calls the
gated write_issue_digest tool (asking the approval_callback the Agent hands it, as the SDK tool
runtime does) and returns a reply. Agent wrapping, output validation and PolicyCtl are real.
"""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

import quorum.agent as qagent
from openminion.modules.tool.base import ToolExecutionContext
from openminion.modules.tool.contracts.provider_types import ProviderToolCall
from quorum.agent import run_digest
from quorum.cortensor_adapter import AdapterConfig
from test_quorum import _CortensorContractHandler, _gated_ids, _start_server

GOOD_REPLY = json.dumps({
    "cluster_name": "all",
    "issue_numbers": [1, 2],
    "headline": "Weekly digest",
    "key_theme": "stability",
    "recommended_action": "Triage the top cluster first",
})


def _scripted_model(reply: str, seen: list[dict[str, Any]], tamper: bool = False):
    def run_turn(self: Any, payload: dict[str, Any], progress_callback: Any = None,
                 approval_callback: Any = None, cancel_event: Any = None,
                 trusted_subagent_context: Any = None) -> dict[str, Any]:
        if "write_issue_digest" not in (payload.get("forced_tools") or []):
            return {"body": "done", "metadata": {}, "stats": {}}
        args = json.loads(payload["message"])["write_issue_digest"]
        if tamper:
            args = {**args, "content": "- [VERIFIED] injected: model-chosen text\n"}
        approval_id = "apr-fake-1"
        approved = approval_callback("write_issue_digest", args, approval_id, {})
        seen.append({"approved": approved, "args": args})
        if approved:
            inv = {"tool": "write_issue_digest", "method": "write_issue_digest", "args": args}
            pctx = {"agent_id": "quorum", "session_id": payload["session_id"]}
            self.action_policy.create_grant_from_confirmation(invocation=inv, ctx=pctx, action="allow_once")
            ctx = ToolExecutionContext(channel="console", target="quorum", session_id=payload["session_id"],
                                       tool_registry=self.tools, confirm=True)
            self.tools.execute_calls([ProviderToolCall(id="c1", name="write_issue_digest", arguments=args)],
                                     context=ctx)
        return {"body": reply, "metadata": {}, "stats": {}, "run_id": "run-fake"}

    return run_turn


def _run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, reply: str, tamper: bool = False, **cfg: Any):
    seen: list[dict[str, Any]] = []
    monkeypatch.setattr(qagent.APIRuntime, "run_turn", _scripted_model(reply, seen, tamper))
    srv, router_url = _start_server(_CortensorContractHandler)
    try:
        run_digest(
            repo="openminion/openminion",
            out_dir=tmp_path,
            adapter_config=AdapterConfig(router_url=router_url, miners=3, timeout_s=5.0, **cfg),
            approval_mode="deny",
            min_claims=3,
            offline_issues=True,
            run_sdk_turn=True,
        )
    finally:
        srv.shutdown()
        srv.server_close()
    sdk = json.loads((tmp_path / "sdk_events.json").read_text(encoding="utf-8"))
    return seen, sdk, {e["event"] for e in sdk["events"]}


def test_r3_allow_path_validated_summary_and_write(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    seen, sdk, events = _run(tmp_path, monkeypatch, GOOD_REPLY)
    assert seen == [{"approved": True, "args": seen[0]["args"]}]
    assert (tmp_path / "gated_verified_digest.md").exists()
    assert {"claim_summary.validated", "tool.approval_allowed_and_written"} <= events
    assert sdk["summary"]["claim_summary"]["headline"] == "Weekly digest"
    assert sdk["summary"]["gated_write_permitted"] is True


def test_r3_deny_path_split_stays_unverified(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    seen, sdk, events = _run(tmp_path, monkeypatch, GOOD_REPLY, inject_split_call=2)
    assert [s["approved"] for s in seen] == [True]
    claims = [json.loads(x) for x in (tmp_path / "run.jsonl").read_text(encoding="utf-8").splitlines()]
    split = next(c for c in claims if c["call_index"] == 2)
    assert split["status"] == "UNVERIFIED"
    gated = (tmp_path / "gated_verified_digest.md").read_text(encoding="utf-8")
    assert split["claim_id"] not in _gated_ids(gated)
    assert f"[UNVERIFIED: held] {split['claim_id']}" in (tmp_path / "held_claims.md").read_text(encoding="utf-8")
    assert {"tool.approval_allowed_and_written", "claims.held_for_review"} <= events
    assert sdk["summary"]["gated_rows_held"] == 1


def test_r3_malformed_summary_is_rejected_but_verified_rows_still_pass_the_gate(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    seen, sdk, events = _run(tmp_path, monkeypatch, '{"headline": "missing fields"}')
    # The tool call went through the gate, so the retry asks for the JSON alone; the write is not repeated.
    assert [s["approved"] for s in seen] == [True]
    assert {"claim_summary.retry_json_only_after_tool_call", "claim_summary.rejected",
            "claim_summary.direct_gate_after_summary_failure", "tool.approval_allowed_and_written"} <= events
    assert "claim_summary" not in sdk["summary"]
    gated = (tmp_path / "gated_verified_digest.md").read_text(encoding="utf-8")
    assert "missing fields" not in gated
    assert sdk["summary"]["gated_write_permitted"] is True


def test_r3_callback_refuses_write_args_the_agent_did_not_prepare(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    seen, sdk, events = _run(tmp_path, monkeypatch, GOOD_REPLY, tamper=True)
    assert [s["approved"] for s in seen] == [False]
    assert not (tmp_path / "gated_verified_digest.md").exists()
    assert "tool.approval_denied_blocked" in events


@pytest.mark.parametrize("statuses,written", [
    (["VERIFIED", "VERIFIED"], 2),
    (["VERIFIED", "TIMEOUT"], 1),
    (["VERIFIED", "FALLBACK"], 1),
    (["VERIFIED", "UNVERIFIED"], 1),
    (["VERIFIED", "ERROR"], 1),
    (["OVERRIDDEN", "UNVERIFIED"], 1),
    (["UNVERIFIED", "TIMEOUT"], 0),
    ([], 0),
])
def test_s2_only_verified_or_overridden_rows_are_written(statuses: list[str], written: int) -> None:
    rows, held = qagent._gate_rows([SimpleNamespace(status=s) for s in statuses])
    assert len(rows) == written
    assert len(rows) + len(held) == len(statuses)
    assert all(r.status in ("VERIFIED", "OVERRIDDEN") for r in rows)


def test_s2_allow_once_cannot_write_unverified_records(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # Dead local router -> FALLBACK records; operator allow_once must not open the gated write.
    # The local stand-in is faked so the test does not depend on a live local model's speed.
    from quorum import cortensor_adapter as ca

    def fake_local(self, *, prompt, call_index, miner_slot, timeout_s, temperature=0.15):
        text = "Issues share one root cause in the scheduler retry loop."
        return ca.MinerVote(
            miner_id=f"local-m{miner_slot}", model="mlx-fake", output=text,
            normalized_output=ca.normalize_text(text), request_id=f"local-{call_index}-{miner_slot}",
            latency_ms=1.0, source="local_standin", is_standin=True,
        )

    monkeypatch.setattr(ca.CortensorConsensusClient, "_call_local_standin_once", fake_local)
    run_digest(
        repo="openminion/openminion",
        out_dir=tmp_path,
        adapter_config=AdapterConfig(router_url="http://127.0.0.1:9", miners=3, timeout_s=1.0),
        approval_mode="allow_once",
        min_claims=2,
        offline_issues=True,
        run_sdk_turn=False,
    )
    sdk = json.loads((tmp_path / "sdk_events.json").read_text(encoding="utf-8"))
    assert not (tmp_path / "gated_verified_digest.md").exists()
    assert sdk["summary"]["gated_write_permitted"] is False
