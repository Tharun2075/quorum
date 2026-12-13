"""Cortensor redundancy is requested from the router, not faked by N single-replica calls.

Docs (read 2026-12-13): delegate-and-validate v3 spec puts redundancy in
``consensus.replicas`` (1/3/5) with ``aggregation`` and ``disagreement_policy``; the
response carries ``consensus.verdicts``:
https://docs.cortensor.network/community-and-ecosystem/products-and-agents/corgent/delegate-and-validate-v3-spec-explicit-redundancy-and-consensus.md
The live router could not be captured as a fixture: /api/v1/ping on router1-t0 and
router1-t1a returned HTTP 502 at 2026-12-13T02:26:24Z, so the contract server stands in.
"""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler
from typing import Any

from quorum.cortensor_adapter import AdapterConfig, CortensorConsensusClient
from test_quorum import _start_server


class _ReplicaRouter(BaseHTTPRequestHandler):
    payloads: list[dict[str, Any]] = []
    return_verdicts = True

    def log_message(self, format: str, *args: Any) -> None:
        return

    def do_POST(self) -> None:
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", "0"))) or "{}")
        _ReplicaRouter.payloads.append(body)
        n = int((body.get("consensus") or {}).get("replicas") or 1)
        text = "Bounded config handling fixes tracked issue #12 at startup."
        if self.return_verdicts:
            out = {"task_id": "t-1", "consensus": {"replicas": n, "agreement": 1.0, "verdicts": [
                {"miner_id": f"m-{i}", "model": "gpt-oss-20b", "content": text} for i in range(n)]}}
        else:
            out = {"task_id": "t-1", "miner_id": "m-0", "content": text}
        raw = json.dumps(out).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)


def _votes(return_verdicts: bool) -> list[Any]:
    _ReplicaRouter.payloads = []
    _ReplicaRouter.return_verdicts = return_verdicts
    srv, url = _start_server(_ReplicaRouter)
    try:
        adapter = CortensorConsensusClient(AdapterConfig(router_url=url, miners=3, timeout_s=5.0))
        return adapter._collect_votes(prompt="p #12", call_index=1, timeout_s=5.0, use_cortensor=True)
    finally:
        srv.shutdown()
        srv.server_close()


def test_a_delegate_asks_router_for_all_replicas() -> None:
    votes = _votes(return_verdicts=True)
    assert len(_ReplicaRouter.payloads) == 1
    consensus = _ReplicaRouter.payloads[0]["consensus"]
    assert consensus["replicas"] == 3
    assert consensus["disagreement_policy"] == "return_all"
    assert [v.miner_id for v in votes] == ["m-0", "m-1", "m-2"]
    assert all(v.source == "cortensor_delegate" for v in votes)


def test_a_single_result_router_is_topped_up_per_slot() -> None:
    votes = _votes(return_verdicts=False)
    assert len(votes) == 3
    assert [p["consensus"]["replicas"] for p in _ReplicaRouter.payloads] == [3, 1, 1]
