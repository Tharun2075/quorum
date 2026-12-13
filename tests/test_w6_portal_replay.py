"""Replay one recorded real Cortensor Portal answer through the adapter.

The fixture evidence/fixtures/portal_recorded_response.json is copied from the
2026-12-13 recorded run (evidence/portal_calls.jsonl + evidence/portal-cce24d766e/run.jsonl),
so these tests check the adapter against the Portal's own shape, not a shape we made up.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from cortensor_router_stub import make_server  # noqa: E402
from quorum.consensus import parse_decision  # noqa: E402
from quorum.cortensor_adapter import AdapterConfig, CortensorConsensusClient  # noqa: E402

FIXTURE = ROOT / "evidence" / "fixtures" / "portal_recorded_response.json"


def _recorded() -> dict:
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def test_fixture_matches_the_recorded_run_files():
    rec = _recorded()
    rid = rec["headers"]["x-request-id"]
    calls = [json.loads(line) for line in (ROOT / "evidence" / "portal_calls.jsonl").read_text().splitlines() if rid in line]
    assert calls and calls[0]["http"] == rec["http_status"] == 200
    assert calls[0]["usage"] == rec["body"]["usage"]
    run_text = (ROOT / "evidence" / "portal-cce24d766e" / "run.jsonl").read_text()
    assert json.dumps(rec["body"]["choices"][0]["message"]["content"])[1:-1] in run_text


def test_adapter_parses_the_recorded_portal_response(monkeypatch):
    rec = _recorded()

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path.endswith("/chat/completions")
        return httpx.Response(rec["http_status"], json=rec["body"], headers=rec["headers"])

    real_client = httpx.Client
    monkeypatch.setattr(httpx, "Client", lambda **kw: real_client(transport=httpx.MockTransport(handler), **kw))
    adapter = CortensorConsensusClient(AdapterConfig(portal_api_key="test-key", portal_base_url="https://portal.test/v1"))
    vote = adapter._call_portal_once(prompt="cluster", call_index=2, miner_slot=2, model=rec["model"])
    assert vote.request_id == rec["headers"]["x-request-id"]
    assert vote.output == rec["body"]["choices"][0]["message"]["content"]
    assert vote.source == "cortensor_portal" and vote.is_standin is False
    assert parse_decision(vote.output) is not None


def test_stub_portal_route_serves_the_recorded_shape():
    rec = _recorded()
    srv, _state, url = make_server()
    try:
        adapter = CortensorConsensusClient(AdapterConfig(portal_api_key="test-key", portal_base_url=f"{url}/v1"))
        vote = adapter._call_portal_once(prompt="cluster", call_index=2, miner_slot=2, model=rec["model"])
    finally:
        srv.shutdown()
    assert vote.request_id == rec["headers"]["x-request-id"]
    assert vote.output == rec["body"]["choices"][0]["message"]["content"]
