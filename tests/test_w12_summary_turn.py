"""W12: the claim_summary Agent turn writes the gated digest itself on a local model.

The forced write_issue_digest call carries only the filename; the tool writes the digest the gate
prepared from the verified rows, so a local model with a short reply cap no longer has to echo it.
A provider error gets one stricter retry; if the turn still fails, the orchestrator fallback write
is stamped in the file and in the events.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

import quorum.agent as qagent
from openminion import ProviderError
from quorum.cortensor_adapter import AdapterConfig
from quorum.tools import build_quorum_tools
from quorum.agent import run_digest
from test_quorum import _CortensorContractHandler, _start_server
from test_r3_sdk import GOOD_REPLY, _run, _scripted_model

FALLBACK_EVENTS = {"claim_summary.rejected", "claim_summary.direct_gate_after_summary_failure",
                   "claim_summary.fallback_write"}


def test_w12_filename_only_call_writes_the_prepared_digest(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    seen, sdk, events = _run(tmp_path, monkeypatch, GOOD_REPLY)
    assert seen[0]["args"] == {"filename": "gated_verified_digest.md"}
    assert seen[0]["approved"] is True
    gated = (tmp_path / "gated_verified_digest.md").read_text(encoding="utf-8")
    assert "[VERIFIED]" in gated and "orchestrator fallback" not in gated
    assert {"claim_summary.validated", "tool.approval_allowed_and_written"} <= events
    assert not events & FALLBACK_EVENTS
    assert sdk["summary"]["digest_written_by"] == "agent_turn"


def _flaky(fails: int, seen: list[dict[str, Any]]):
    good = _scripted_model(GOOD_REPLY, seen)
    calls = {"n": 0}

    def run_turn(self: Any, payload: dict[str, Any], *a: Any, **kw: Any) -> dict[str, Any]:
        if "write_issue_digest" in (payload.get("forced_tools") or []):
            calls["n"] += 1
            if calls["n"] <= fails:
                raise ProviderError("provider returned an empty response", code="EMPTY_PROVIDER_RESPONSE")
        return good(self, payload, *a, **kw)

    return run_turn


def _run_flaky(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fails: int):
    seen: list[dict[str, Any]] = []
    monkeypatch.setattr(qagent.APIRuntime, "run_turn", _flaky(fails, seen))
    srv, router_url = _start_server(_CortensorContractHandler)
    try:
        run_digest(
            repo="openminion/openminion",
            out_dir=tmp_path,
            adapter_config=AdapterConfig(router_url=router_url, miners=3, timeout_s=5.0),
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


def test_w12_provider_error_gets_one_stricter_retry(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    seen, sdk, events = _run_flaky(tmp_path, monkeypatch, fails=1)
    assert "claim_summary.retry_after_provider_error" in events
    assert {"claim_summary.validated", "tool.approval_allowed_and_written"} <= events
    assert not events & FALLBACK_EVENTS
    assert sdk["summary"]["digest_written_by"] == "agent_turn"


def test_w12_fallback_write_is_stamped(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    seen, sdk, events = _run_flaky(tmp_path, monkeypatch, fails=2)
    assert {"claim_summary.rejected", "claim_summary.fallback_write"} <= events
    assert "claim_summary.validated" not in events
    gated = (tmp_path / "gated_verified_digest.md").read_text(encoding="utf-8")
    assert gated.startswith("<!-- written by the orchestrator fallback: the claim_summary Agent turn failed")
    assert sdk["summary"]["digest_written_by"] == "orchestrator_fallback"


def test_w12_runtime_config_lifts_the_local_reply_cap(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("QUORUM_LOCAL_MAX_TOKENS", raising=False)
    cfg = AdapterConfig(router_url="http://127.0.0.1:9", local_model="qwen-test")
    path = qagent._build_portable_runtime_config(
        base_config_path=tmp_path / "none.json", adapter_config=cfg, runtime_dir=tmp_path / "rt")
    assert json.loads(path.read_text(encoding="utf-8"))["providers"]["openai"]["max_tokens"] == 2048
    monkeypatch.setenv("QUORUM_LOCAL_MAX_TOKENS", "4096")
    path = qagent._build_portable_runtime_config(
        base_config_path=tmp_path / "none.json", adapter_config=cfg, runtime_dir=tmp_path / "rt")
    assert json.loads(path.read_text(encoding="utf-8"))["providers"]["openai"]["max_tokens"] == 4096


def test_w12_tool_writes_prepared_content_only_when_content_is_empty(tmp_path: Path) -> None:
    prepared = {"gated_verified_digest.md": "- [VERIFIED] c1: prepared\n"}
    cfg = AdapterConfig(router_url="http://127.0.0.1:9")
    _, _, write = build_quorum_tools(adapter_config=cfg, output_dir=tmp_path, prepared_digests=prepared)
    out = json.loads(write(filename="gated_verified_digest.md"))
    assert out["content_source"] == "prepared_from_verified_rows"
    assert (tmp_path / "gated_verified_digest.md").read_text(encoding="utf-8") == prepared["gated_verified_digest.md"]
    out = json.loads(write(filename="other.md", content="x"))
    assert out["content_source"] == "argument"


def test_w12_prose_after_tool_call_gets_a_json_only_retry(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # Local model: the forced write call goes through the gate, but the closing reply is prose, not JSON.
    seen: list[dict[str, Any]] = []
    tool_turn = _scripted_model("The digest has been written.", seen)
    json_turns: list[dict[str, Any]] = []

    def run_turn(self: Any, payload: dict[str, Any], *a: Any, **kw: Any) -> dict[str, Any]:
        msg = payload.get("message") or ""
        if "write_issue_digest" not in (payload.get("forced_tools") or []) and msg.startswith('{"claims"'):
            json_turns.append(payload)
            return {"body": GOOD_REPLY, "metadata": {}, "stats": {}, "run_id": "run-json"}
        return tool_turn(self, payload, *a, **kw)

    monkeypatch.setattr(qagent.APIRuntime, "run_turn", run_turn)
    srv, router_url = _start_server(_CortensorContractHandler)
    try:
        run_digest(repo="openminion/openminion", out_dir=tmp_path,
                   adapter_config=AdapterConfig(router_url=router_url, miners=3, timeout_s=5.0),
                   approval_mode="deny", min_claims=3, offline_issues=True, run_sdk_turn=True)
    finally:
        srv.shutdown()
    sdk = json.loads((tmp_path / "sdk_events.json").read_text(encoding="utf-8"))
    by_name = {e["event"]: e for e in sdk["events"]}
    assert len(seen) == 1 and seen[0]["approved"] is True  # one gated write, never repeated
    assert len(json_turns) == 1
    retry = by_name["claim_summary.retry_json_only_after_tool_call"]
    assert retry["raw_reply_head"] == "The digest has been written." and retry["file_written"] is True
    assert {"claim_summary.validated", "tool.approval_allowed_and_written"} <= set(by_name)
    assert not set(by_name) & FALLBACK_EVENTS
    assert sdk["summary"]["digest_written_by"] == "agent_turn"
    gated = (tmp_path / "gated_verified_digest.md").read_text(encoding="utf-8")
    assert "[VERIFIED]" in gated and "orchestrator fallback" not in gated


CANNED_UNVERIFIED = (
    "[act] closure judgment unavailable; turn marked unverified and stopped. Inspect the closure judge before "
    "retrying; earlier tool side effects may exist."
)


def test_w12b_closure_unverified_is_checked_by_gate_record(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # Local model: the forced write goes through the gate, then the SDK's own closure judge fails and the
    # reply becomes the canned act_closure_unverified text. The write is checked against the gate's record,
    # stamped as such (judge not passed), and the summary JSON comes from a no-tool turn.
    seen: list[dict[str, Any]] = []
    tool_turn = _scripted_model(CANNED_UNVERIFIED, seen)
    json_turns: list[dict[str, Any]] = []

    def run_turn(self: Any, payload: dict[str, Any], *a: Any, **kw: Any) -> dict[str, Any]:
        msg = payload.get("message") or ""
        if "write_issue_digest" not in (payload.get("forced_tools") or []) and msg.startswith('{"claims"'):
            json_turns.append(payload)
            return {"body": GOOD_REPLY, "metadata": {}, "stats": {}, "run_id": "run-json"}
        return tool_turn(self, payload, *a, **kw)

    monkeypatch.setattr(qagent.APIRuntime, "run_turn", run_turn)
    srv, router_url = _start_server(_CortensorContractHandler)
    try:
        run_digest(repo="openminion/openminion", out_dir=tmp_path,
                   adapter_config=AdapterConfig(router_url=router_url, miners=3, timeout_s=5.0),
                   approval_mode="deny", min_claims=3, offline_issues=True, run_sdk_turn=True)
    finally:
        srv.shutdown()
    sdk = json.loads((tmp_path / "sdk_events.json").read_text(encoding="utf-8"))
    names = [e["event"] for e in sdk["events"]]
    by_name = {e["event"]: e for e in sdk["events"]}
    stamp = by_name["claim_summary.closure_unverified_checked_by_gate_record"]
    assert stamp["closure_judge_passed"] is False
    assert stamp["gate_decisions"] == [True] and stamp["file_written"] is True and stamp["file_matches_gated_rows"]
    assert names.index("claim_summary.closure_unverified_checked_by_gate_record") < names.index(
        "claim_summary.validated")
    assert len(seen) == 1 and len(json_turns) == 1
    assert not set(by_name) & FALLBACK_EVENTS
    assert sdk["summary"]["digest_written_by"] == "agent_turn"


def test_w12b_plain_prose_gets_no_closure_stamp(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    seen: list[dict[str, Any]] = []
    monkeypatch.setattr(qagent.APIRuntime, "run_turn", _scripted_model(GOOD_REPLY, seen))
    srv, router_url = _start_server(_CortensorContractHandler)
    try:
        run_digest(repo="openminion/openminion", out_dir=tmp_path,
                   adapter_config=AdapterConfig(router_url=router_url, miners=3, timeout_s=5.0),
                   approval_mode="deny", min_claims=3, offline_issues=True, run_sdk_turn=True)
    finally:
        srv.shutdown()
    sdk = json.loads((tmp_path / "sdk_events.json").read_text(encoding="utf-8"))
    assert "claim_summary.closure_unverified_checked_by_gate_record" not in {e["event"] for e in sdk["events"]}
