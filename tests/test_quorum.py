"""Tests covering T1-T9 for Quorum (consensus, fault injection, resume, replay, workbench)."""

from __future__ import annotations

import json
import re
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any

import pytest
from openminion import MemoryBundle
from openminion.modules.memory.portability import export_bundle, import_bundle, load_bundle, save_bundle

from quorum.agent import replay_call, resume_digest, run_digest
from quorum.consensus import normalize_text, pairwise_similarity, score_miner_votes
from quorum.cortensor_adapter import AdapterConfig, CortensorConsensusClient
from quorum.github_issues import cluster_issues, fetch_issues
from quorum.models import MinerVote


def _gated_ids(text: str, stamp: str | None = None) -> set[str]:
    """Exact claim ids on gated rows (a chunk id like cluster-x-2 must not count as cluster-x)."""
    rows = re.findall(r"^- \[([^\]]*)\] (\S+?)(?: \[priority disputed|:)", text, flags=re.M)
    return {cid for st, cid in rows if stamp is None or st == stamp}


class _CortensorContractHandler(BaseHTTPRequestHandler):
    """Local HTTP test server implementing Cortensor /api/v3/delegate and /api/v3/validate."""

    call_counter = 0

    def log_message(self, format: str, *args: Any) -> None:
        return

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(length) or "{}")
        if self.path == "/api/v3/delegate":
            _CortensorContractHandler.call_counter += 1
            prompt = str(body.get("objective") or "")
            # Deterministic concise summary citing issue numbers found in prompt
            tokens = [tok for tok in prompt.split() if tok.startswith("#")]
            tag = ", ".join(tokens[:3]) if tokens else "#0"
            payload = {
                "request_id": body.get("request_id") or f"mock-del-{self.call_counter}",
                "miner_id": f"cortensor-miner-{(self.call_counter % 3) + 1:02d}",
                "model": "gpt-oss-20b",
                "content": f"OpenMinion cluster digest confirms tracked issues {tag} require bounded config and runtime handling.",
            }
            raw = json.dumps(payload).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return

        if self.path == "/api/v3/validate":
            payload = {
                "request_id": body.get("request_id") or "mock-val-1",
                "verdict": "VALID",
                "confidence": 0.94,
            }
            raw = json.dumps(payload).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return

        self.send_response(404)
        self.end_headers()


class _LocalStandinHandler(BaseHTTPRequestHandler):
    """Local OpenAI-compatible stand-in endpoint for offline router-down tests."""

    def log_message(self, format: str, *args: Any) -> None:
        return

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(length) or "{}")
        msgs = body.get("messages") or []
        user_msg = str(msgs[-1].get("content", "")) if msgs else ""
        tokens = [tok for tok in user_msg.split() if tok.startswith("#")]
        tag = ", ".join(tokens[:2]) if tokens else "#0"
        payload = {
            "id": "chatcmpl-local-standin-test",
            "model": "local-open-model",
            "choices": [
                {
                    "index": 0,
                    "finish_reason": "stop",
                    "message": {
                        "role": "assistant",
                        "content": f"Local stand-in summary for {tag} verified across stand-in voters.",
                    },
                }
            ],
        }
        raw = json.dumps(payload).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)


def _start_server(handler_cls: type[BaseHTTPRequestHandler]) -> tuple[HTTPServer, str]:
    srv = HTTPServer(("127.0.0.1", 0), handler_cls)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    host, port = srv.server_address
    return srv, f"http://{host}:{port}"


def test_consensus_exact_and_split_scoring() -> None:
    votes_ok = [
        MinerVote(miner_id="m1", model="a", output="Issue #1088 breaks doctor --json output.", normalized_output=normalize_text("Issue #1088 breaks doctor --json output."), request_id="r1"),
        MinerVote(miner_id="m2", model="a", output="Issue #1088 breaks doctor --json output!", normalized_output=normalize_text("Issue #1088 breaks doctor --json output!"), request_id="r2"),
        MinerVote(miner_id="m3", model="a", output="Issue #1088 breaks doctor --json output", normalized_output=normalize_text("Issue #1088 breaks doctor --json output"), request_id="r3"),
    ]
    eval_ok = score_miner_votes(votes_ok, threshold=0.67)
    assert eval_ok.agreement_score == 1.0
    assert not eval_ok.is_split

    votes_split = [
        MinerVote(miner_id="m1", model="a", output="Issue #812 is about MCP config validation.", normalized_output="issue #812 is about mcp config validation", request_id="r1"),
        MinerVote(miner_id="m2", model="a", output="Windows UTF-8 BOM decoder fails on legacy json.", normalized_output="windows utf 8 bom decoder fails on legacy json", request_id="r2"),
        MinerVote(miner_id="m3", model="a", output="A2A server doubles https prefix in origin.", normalized_output="a2a server doubles https prefix in origin", request_id="r3"),
    ]
    eval_split = score_miner_votes(votes_split, threshold=0.67)
    assert eval_split.is_split
    assert eval_split.agreement_score < 0.67
    assert pairwise_similarity("abc", "abc") == 1.0


def test_offline_issue_snapshot_and_clustering() -> None:
    issues, src = fetch_issues("openminion/openminion", limit=25, offline=True)
    assert src.startswith("fixture:")
    assert len(issues) >= 10
    clusters = cluster_issues(issues)
    assert len(clusters) >= 3


def test_t1_cortensor_delegate_validate_10_claims(tmp_path: Path) -> None:
    srv, router_url = _start_server(_CortensorContractHandler)
    try:
        cfg = AdapterConfig(router_url=router_url, miners=3, timeout_s=5.0)
        res = run_digest(
            repo="openminion/openminion",
            out_dir=tmp_path,
            adapter_config=cfg,
            approval_mode="deny",
            min_claims=10,
            offline_issues=True,
            run_sdk_turn=False,
        )
        assert res["completed_claims"] >= 10
        assert res["used_standin"] is False
        digest_text = Path(res["digest_md"]).read_text(encoding="utf-8")
        assert "AI-generated" in digest_text
        assert "FALLBACK" not in digest_text.split("## Claims", 1)[1]
        assert Path(res["workbench_html"]).exists()
    finally:
        srv.shutdown()
        srv.server_close()


def test_t2_split_vote_retry_and_approval_deny_vs_allow(tmp_path: Path) -> None:
    srv, router_url = _start_server(_CortensorContractHandler)
    try:
        # Path A: deny -> UNVERIFIED with all miner outputs attached, no VERIFIED stamp
        dir_deny = tmp_path / "deny"
        cfg_deny = AdapterConfig(router_url=router_url, miners=3, timeout_s=5.0, inject_split_call=2)
        res_deny = run_digest(
            repo="openminion/openminion",
            out_dir=dir_deny,
            adapter_config=cfg_deny,
            approval_mode="deny",
            min_claims=3,
            offline_issues=True,
            run_sdk_turn=False,
        )
        lines = [json.loads(x) for x in Path(res_deny["run_jsonl"]).read_text(encoding="utf-8").splitlines()]
        call2 = next(r for r in lines if r["call_index"] == 2)
        assert call2["retried"] is True
        assert call2["approval_decision"] == "deny"
        assert call2["status"] == "UNVERIFIED"
        assert len(call2["miners"]) == 3
        assert "UNVERIFIED" in Path(res_deny["digest_md"]).read_text(encoding="utf-8")
        # Per-claim gate: VERIFIED rows are written, the denied split is held, never shown as settled
        gated_deny = (dir_deny / "gated_verified_digest.md").read_text(encoding="utf-8")
        assert call2["claim_id"] not in _gated_ids(gated_deny)
        assert "UNVERIFIED" not in gated_deny
        held_deny = (dir_deny / "held_claims.md").read_text(encoding="utf-8")
        assert f"[UNVERIFIED: held] {call2['claim_id']}" in held_deny
        deny_sdk = json.loads((dir_deny / "sdk_events.json").read_text(encoding="utf-8"))
        assert deny_sdk["summary"]["tools_executed_count"] >= 4
        assert deny_sdk["summary"]["gated_write_permitted"] is True
        assert deny_sdk["summary"]["gated_rows_held"] == 1
        assert any(ev["event"] == "claims.held_for_review" for ev in deny_sdk["events"])

        # Path B: allow_once -> the split claim is OVERRIDDEN (never VERIFIED); it is written,
        # marked as an operator override, not as consensus-verified
        dir_allow = tmp_path / "allow"
        cfg_allow = AdapterConfig(router_url=router_url, miners=3, timeout_s=5.0, inject_split_call=2)
        res_allow = run_digest(
            repo="openminion/openminion",
            out_dir=dir_allow,
            adapter_config=cfg_allow,
            approval_mode="allow_once",
            min_claims=3,
            offline_issues=True,
            run_sdk_turn=False,
        )
        lines_a = [json.loads(x) for x in Path(res_allow["run_jsonl"]).read_text(encoding="utf-8").splitlines()]
        call2_a = next(r for r in lines_a if r["call_index"] == 2)
        assert call2_a["retried"] is True
        assert call2_a["approval_decision"] == "allow_once"
        assert call2_a["status"] == "OVERRIDDEN"
        gated_allow = (dir_allow / "gated_verified_digest.md").read_text(encoding="utf-8")
        assert f"[OVERRIDDEN: operator allow_once, not consensus-verified] {call2_a['claim_id']}" in gated_allow
        assert call2_a["claim_id"] not in _gated_ids(gated_allow, "VERIFIED")
        assert not (dir_allow / "held_claims.md").exists()
        allow_sdk = json.loads((dir_allow / "sdk_events.json").read_text(encoding="utf-8"))
        assert allow_sdk["summary"]["gated_write_permitted"] is True
    finally:
        srv.shutdown()
        srv.server_close()


def test_t3_router_down_standin_banner_and_stamp(tmp_path: Path) -> None:
    fb_srv, fb_url = _start_server(_LocalStandinHandler)
    try:
        # Closed port forces ProviderError -> local stand-in
        cfg = AdapterConfig(
            router_url="http://127.0.0.1:9",
            local_base_url=fb_url,
            local_model="local-open-model",
            miners=3,
            timeout_s=2.0,
        )
        res = run_digest(
            repo="openminion/openminion",
            out_dir=tmp_path,
            adapter_config=cfg,
            min_claims=3,
            offline_issues=True,
            run_sdk_turn=False,
        )
        assert res["used_standin"] is True
        html = Path(res["workbench_html"]).read_text(encoding="utf-8")
        assert "LOCAL STAND-IN MODE ACTIVE" in html
        assert "badge-FALLBACK" in html
        assert "#26416B" in html and "#D98E04" in html
    finally:
        fb_srv.shutdown()
        fb_srv.server_close()


def test_t4_turn_timeout_bounded_and_resumable(tmp_path: Path) -> None:
    class _SlowHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:
            return

        def do_POST(self) -> None:
            import time
            time.sleep(0.25)
            self.send_response(200)
            self.end_headers()

    srv, slow_url = _start_server(_SlowHandler)
    try:
        cfg = AdapterConfig(
            router_url=slow_url,
            local_base_url=slow_url,
            miners=1,
            timeout_s=5.0,
            force_timeout_call=1,
        )
        client = CortensorConsensusClient(cfg)
        rec = client.run_consensus_call(
            call_index=1,
            claim_id="c-timeout",
            cluster_name="test",
            issue_numbers=[1088],
            prompt="Timeout probe",
        )
        assert rec.status == "TIMEOUT"
        assert "TurnTimeoutError" in (rec.disagreement_reason or "")
    finally:
        srv.shutdown()
        srv.server_close()


def test_t5_and_t6_session_resume_and_offline_replay(tmp_path: Path) -> None:
    srv, router_url = _start_server(_CortensorContractHandler)
    try:
        cfg = AdapterConfig(router_url=router_url, miners=3, timeout_s=5.0, inject_split_call=7)
        paused = run_digest(
            repo="openminion/openminion",
            out_dir=tmp_path,
            adapter_config=cfg,
            min_claims=10,
            stop_after=5,
            offline_issues=True,
            run_sdk_turn=False,
        )
        assert paused["status"] == "paused"
        assert paused["completed_claims"] == 5

        resumed = resume_digest(
            session_id=paused["session_id"],
            out_dir=tmp_path,
            adapter_config=cfg,
            offline_issues=True,
        )
        assert resumed["resumed_from_count"] == 5
        assert resumed["completed_claims"] == 10
        assert resumed["unique_claims"] == 10

        # T6: offline deterministic replay of call 7
        replayed = replay_call(Path(resumed["run_jsonl"]), call_index=7)
        assert replayed.call_index == 7
        assert replayed.retried is True
        assert replayed.status == "UNVERIFIED"
    finally:
        srv.shutdown()
        srv.server_close()


def test_memory_bundle_roundtrip(tmp_path: Path) -> None:
    bundle = export_bundle(
        [{"session_id": "s-prev", "total_claims": 10}],
        metadata={"app": "quorum"},
    )
    path = tmp_path / "mem.json"
    save_bundle(bundle, path)
    loaded = load_bundle(path)
    summary = import_bundle(loaded, trust_mode="direct")
    assert summary["item_count"] == 1
    assert isinstance(loaded, MemoryBundle)


def test_openminion_tool_scopes_and_approval_policy(tmp_path: Path) -> None:
    """Verify READ_ONLY vs WRITE_SAFE+dangerous=True tool scopes in OpenMinion ToolRegistry."""
    from openminion.modules.tool.registry import ToolRegistry
    from openminion.modules.tool.framework import derive_tool_specs
    from quorum.tools import build_quorum_tools

    fetch_tool, quorum_tool, write_tool = build_quorum_tools(
        adapter_config=AdapterConfig(),
        output_dir=tmp_path,
        offline_issues=True,
    )
    reg = ToolRegistry()
    specs = {}
    for fn in (fetch_tool, quorum_tool, write_tool):
        for spec in derive_tool_specs(fn.tool_family_spec()):
            reg.add(spec)
            specs[spec.name] = spec

    assert specs["fetch_openminion_issues"].min_scope == "READ_ONLY"
    assert specs["fetch_openminion_issues"].idempotent is True
    assert specs["quorum_consensus_call"].min_scope == "READ_ONLY"
    assert specs["write_issue_digest"].min_scope == "WRITE_SAFE"
    assert specs["write_issue_digest"].dangerous is True


def test_workbench_brand_tokens_and_secret_hygiene(tmp_path: Path) -> None:
    """Verify single-file HTML workbench uses locked brand tokens and contains no secrets."""
    from quorum.models import IssueDigestReport
    from quorum.workbench import render_workbench_html

    report = IssueDigestReport(
        repo="openminion/openminion",
        session_id="s-brand",
        generated_at="2026-12-12T10:00:00+00:00",
        used_standin=False,
        total_claims=1,
        verified_count=1,
    )
    html = render_workbench_html(report=report, records=[])
    for token in ("#FAF8F3", "#13110E", "#26416B", "#D98E04", "#2E7D4F", "Space Grotesk", "JetBrains Mono", "Tally ring", "Replay Call"):
        assert token in html
    for secret_pat in ("sk-", "ghp_", "Bearer "):
        assert secret_pat not in html


def test_safe_url_formats_full_url_without_triple_slash() -> None:
    from quorum.cortensor_adapter import _safe_url

    assert _safe_url("https://router1-t0.cortensor.app/api/v1/delegate?foo=bar") == "https://router1-t0.cortensor.app/api/v1/delegate"


def test_multimodel_local_miners_routing_and_canonical_names(tmp_path: Path) -> None:
    """Verify distinct models are assigned to miner slots 1..3 and shown in workbench."""
    from quorum.cortensor_adapter import append_probe_history, canonical_model_name
    from quorum.workbench import render_workbench_html
    from quorum.models import IssueDigestReport

    assert canonical_model_name(
        "/home/user/.cache/huggingface/hub/models--mlx-community--Qwen3-8B-4bit/snapshots/545dc42"
    ) == "mlx-community/Qwen3-8B-4bit"
    assert canonical_model_name("/Users/Shared/models/mlx-qwen2.5-vl-7b-instruct-8bit") == "mlx-qwen2.5-vl-7b-instruct-8bit"

    # Spin up two distinct local stand-in HTTP servers and route 3 miners across them cleanly.
    srv_a = HTTPServer(("127.0.0.1", 0), _LocalStandinHandler)
    srv_b = HTTPServer(("127.0.0.1", 0), _LocalStandinHandler)
    t_a = threading.Thread(target=srv_a.serve_forever, daemon=True)
    t_b = threading.Thread(target=srv_b.serve_forever, daemon=True)
    t_a.start()
    t_b.start()
    try:
        spec = (
            f"http://127.0.0.1:{srv_a.server_port}/v1|/Users/Shared/models/mlx-qwen2.5-vl-7b-instruct-8bit|m1;"
            f"http://127.0.0.1:{srv_b.server_port}/v1|/tmp/models--mlx-community--gemma-4-e4b-it-8bit/snapshots/abc|m2;"
            f"http://127.0.0.1:{srv_a.server_port}/v1|/tmp/models--mlx-community--Qwen3-8B-4bit/snapshots/def|m3"
        )
        cfg = AdapterConfig.from_env(
            router_url="http://127.0.0.1:9",
            miners=3,
            timeout_s=2.0,
            local_miners_spec=spec,
        )
        client = CortensorConsensusClient(cfg)
        roster = client.resolve_local_miners()
        assert len(roster) == 3
        assert roster[0]["display_model"] == "mlx-qwen2.5-vl-7b-instruct-8bit"
        assert roster[1]["display_model"] == "mlx-community/gemma-4-e4b-it-8bit"
        assert roster[2]["display_model"] == "mlx-community/Qwen3-8B-4bit"

        res = client.run_consensus_call(
            call_index=1,
            claim_id="multi-test-1",
            cluster_name="providers",
            issue_numbers=[12],
            prompt="Summarize #12 cleanly.",
        )
        assert res.status == "FALLBACK"
        assert len(res.miners) == 3

        report = IssueDigestReport(
            repo="openminion/openminion",
            session_id="s-multi",
            generated_at="2026-12-12T11:00:00+00:00",
            used_standin=True,
            total_claims=1,
            fallback_count=1,
        )
        wb = render_workbench_html(report=report, records=[res])
        assert "Miner Roster" in wb

        probe_log = tmp_path / "probe-history.jsonl"
        append_probe_history({"timestamp": "2026-12-12T11:00:00+00:00", "router_probes": [], "local_miners_health": []}, probe_log)
        assert len(probe_log.read_text(encoding="utf-8").splitlines()) == 1
    finally:
        srv_a.shutdown()
        srv_b.shutdown()
        srv_a.server_close()
        srv_b.server_close()


class _CortensorValidateRetryHandler(_CortensorContractHandler):
    """Contract handler where /delegate is unanimous but /api/v3/validate returns RETRY."""

    def do_POST(self) -> None:
        if self.path == "/api/v3/validate":
            length = int(self.headers.get("Content-Length", "0"))
            _ = json.loads(self.rfile.read(length) or "{}")
            payload = {
                "request_id": "cor-val-retry-77",
                "verdict": "RETRY",
                "confidence": 0.31,
            }
            raw = json.dumps(payload).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return
        super().do_POST()


def test_cortensor_validate_retry_or_invalid_forces_unverified_hold(tmp_path: Path) -> None:
    """Verify /api/v3/validate RETRY/INVALID forces UNVERIFIED hold even on 1.00 miner agreement."""
    srv, router_url = _start_server(_CortensorValidateRetryHandler)
    try:
        cfg = AdapterConfig(router_url=router_url, miners=3, timeout_s=5.0)
        res = run_digest(
            repo="openminion/openminion",
            out_dir=tmp_path,
            adapter_config=cfg,
            approval_mode="deny",
            min_claims=2,
            offline_issues=True,
            run_sdk_turn=False,
        )
        rows = [json.loads(line) for line in Path(res["run_jsonl"]).read_text(encoding="utf-8").splitlines()]
        assert len(rows) >= 2
        assert rows[0]["agreement_score"] >= 0.99
        assert rows[0]["validate_verdict"] == "RETRY"
        assert rows[0]["validate_request_id"]
        assert rows[0]["validate_request_id"] in rows[0]["request_ids"]
        assert rows[0]["status"] == "UNVERIFIED"
        digest_md = Path(res["digest_md"]).read_text(encoding="utf-8")
        assert "Validate: `RETRY`" in digest_md
        assert "HOLD" in digest_md
    finally:
        srv.shutdown()
        srv.server_close()


def test_maintainer_triage_row_uses_issue_content_for_1080() -> None:
    """The memory_and_runtime action comes from the cluster_worker summary, never from a fixed template."""
    from quorum.agent import _build_maintainer_triage_rows

    issues, _ = fetch_issues("openminion/openminion", limit=30, offline=True)
    clusters = cluster_issues(issues)
    summary = {
        "cluster_name": "memory_and_runtime",
        "issue_numbers": [1080],
        "headline": "post_completion_critique drops a remembered fact",
        "key_theme": "memory recall after completion",
        "recommended_action": "Fix #1080: keep the remembered fact through post_completion_critique.",
        "via": "handoff",
    }
    rows = _build_maintainer_triage_rows(clusters, [], cluster_summaries={"memory_and_runtime": summary})
    mem_row = next(r for r in rows if r["cluster"] == "memory_and_runtime")
    assert mem_row["action"].endswith(summary["recommended_action"])
    assert "names `#1080` from the issues" in mem_row["action"]
    assert "#1080" in mem_row["links"]

    bare = _build_maintainer_triage_rows(clusters, [])
    for row in bare:
        assert "targeted unit regression tests" not in row["action"]
    assert "No grounded action" in next(r for r in bare if r["cluster"] == "memory_and_runtime")["action"]
