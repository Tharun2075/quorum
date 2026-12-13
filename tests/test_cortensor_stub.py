"""The adapter against a local stub of the Cortensor router contract.

The stub (scripts/cortensor_router_stub.py) rejects any request body that does
not match the contract schema with HTTP 400, so these tests fail if the adapter
sends a wrong, missing or extra field. This is a stub, not the live network.
"""
from __future__ import annotations

import json
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from cortensor_router_stub import SCHEMAS, check_schema, make_server  # noqa: E402
from quorum.cortensor_adapter import AdapterConfig, CortensorConsensusClient  # noqa: E402


@pytest.fixture
def stub(request):
    kwargs = getattr(request, "param", {})
    srv, state, url = make_server(**kwargs)
    yield state, url
    srv.shutdown()
    srv.server_close()


def _run(url: str, call_index: int = 1):
    client = CortensorConsensusClient(AdapterConfig(router_url=url, miners=3, timeout_s=5.0))
    return client.run_consensus_call(
        call_index=call_index, claim_id=f"c{call_index}", cluster_name="auth",
        issue_numbers=[1089, 1092, 1104], prompt="Cluster issues 1089, 1092, 1104.")


def _accepted(state) -> bool:
    return bool(state.log) and all(e["status"] == 200 for e in state.log)


@pytest.mark.parametrize("stub", [{"mode": "agree"}], indirect=True)
def test_agree_is_verified_over_v3(stub):
    state, url = stub
    r = _run(url)
    assert r.status == "VERIFIED"
    assert len(r.miners) == 3 and {m.source for m in r.miners} == {"cortensor_delegate"}
    assert r.validate_verdict == "VALID"
    assert [e["path"] for e in state.log] == ["/api/v3/delegate"] * 3 + ["/api/v3/validate"]
    assert all(e["body"]["request_id"].startswith("cor-del-")
               for e in state.log if e["path"] == "/api/v3/delegate")
    assert _accepted(state)


@pytest.mark.parametrize("stub", [{"mode": "split"}], indirect=True)
def test_split_retries_then_unverified(stub):
    state, url = stub
    r = _run(url)
    assert r.status == "UNVERIFIED" and r.retried is True
    paths = [e["path"] for e in state.log]
    assert paths.count("/api/v3/delegate") == 6 and "/api/v3/validate" not in paths
    assert _accepted(state)


@pytest.mark.parametrize("stub", [{"split_calls": {7}}], indirect=True)
def test_only_call_7_splits(stub):
    state, url = stub
    assert _run(url, call_index=6).status == "VERIFIED"
    assert _run(url, call_index=7).status == "UNVERIFIED"
    assert _accepted(state)


@pytest.mark.parametrize("stub", [{"validate_verdict": "RETRY"}], indirect=True)
def test_validate_retry_holds_unverified(stub):
    _, url = stub
    r = _run(url)
    assert r.status == "UNVERIFIED" and r.validate_verdict == "RETRY"


@pytest.mark.parametrize("stub", [{"v3_enabled": False}], indirect=True)
def test_v3_404_falls_back_to_v1_contract(stub):
    state, url = stub
    r = _run(url)
    assert r.status == "VERIFIED" and r.validate_verdict == "VALID"
    v1 = [e for e in state.log if e["path"].startswith("/api/v1/")]
    assert [e["path"] for e in v1].count("/api/v1/delegate") == 3
    assert all(e["status"] == 200 for e in v1)


def _post(url: str, body, ctype: str = "application/json"):
    data = body if isinstance(body, bytes) else json.dumps(body).encode()
    req = urllib.request.Request(url, data=data, headers={"Content-Type": ctype}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status, json.loads(resp.read())
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read())


GOOD = {"request_id": "x", "objective": "p", "input": {"kind": "text", "payload": "p"},
        "consensus": {"replicas": 1}, "policy": {"tier": "safe"}}


@pytest.mark.parametrize("body,needle", [
    ({k: v for k, v in GOOD.items() if k != "objective"}, "missing field 'body.objective'"),
    ({**GOOD, "prompt": "p"}, "unknown field 'body.prompt'"),
    ({**GOOD, "consensus": {"replicas": "3"}}, "body.consensus.replicas' must be int"),
    ({**GOOD, "consensus": {"replicas": True}}, "body.consensus.replicas' must be int"),
])
def test_wrong_field_gets_400_with_message(stub, body, needle):
    _, url = stub
    code, payload = _post(url + "/api/v3/delegate", body)
    assert code == 400 and needle in payload["error"]


def test_good_body_200_and_bad_transport_400(stub):
    _, url = stub
    assert _post(url + "/api/v3/delegate", GOOD)[0] == 200
    assert _post(url + "/api/v3/delegate", b"{not json")[0] == 400
    assert _post(url + "/api/v3/delegate", GOOD, ctype="text/plain")[0] == 400
    assert _post(url + "/api/v9/delegate", GOOD)[0] == 404


def test_schema_covers_both_versions():
    assert set(SCHEMAS) == {"/api/v3/delegate", "/api/v3/validate",
                            "/api/v1/delegate", "/api/v1/validate"}
    assert check_schema({"session_id": 1, "prompt": "p"}, SCHEMAS["/api/v1/delegate"]) is None
    assert check_schema([], SCHEMAS["/api/v1/delegate"]) == "body must be a JSON object"


def test_prove_script_exits_zero():
    proc = subprocess.run([sys.executable, str(ROOT / "scripts" / "prove_cortensor_route.py")],
                          capture_output=True, text=True, timeout=240)
    assert proc.returncode == 0, proc.stdout[-2000:]
    assert "FAIL" not in proc.stdout.replace("-> FAIL", "")
    assert "checks passed -> PASS" in proc.stdout


def test_probe_endpoints_payloads_pass_stub_schema(stub, monkeypatch):
    """The adapter's probe bodies are accepted too. Every host except the stub
    is blocked before sending, so no request reaches the real Cortensor network."""
    import httpx

    import quorum.cortensor_adapter as ca

    state, url = stub
    stub_host = httpx.URL(url).netloc
    real_client = httpx.Client

    def _only_stub(request):
        if request.url.netloc != stub_host:
            raise httpx.ConnectError(f"blocked in test: {request.url.host}")

    monkeypatch.setattr(ca.httpx, "Client",
                        lambda *a, **kw: real_client(*a, event_hooks={"request": [_only_stub]}, **kw))
    client = CortensorConsensusClient(AdapterConfig(router_url=url, miners=3, timeout_s=5.0))
    client.probe_endpoints()
    posts = [e for e in state.log if e["path"] in SCHEMAS]
    assert {e["path"] for e in posts} == {"/api/v1/delegate", "/api/v1/validate", "/api/v3/delegate"}
    assert all(e["status"] == 200 for e in posts), [e["error"] for e in posts]
