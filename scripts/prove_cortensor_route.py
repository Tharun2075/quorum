#!/usr/bin/env python3
"""Prove offline that Quorum's adapter speaks the Cortensor router contract.

Starts scripts/cortensor_router_stub.py on a free local port, points the real
adapter (src/quorum/cortensor_adapter.py) at it and runs the route end to end:
delegate -> 3 miners -> score -> validate -> VERIFIED / UNVERIFIED.
The stub checks every request body against the contract schema (400 on a
wrong field), so a PASS means the adapter's requests were accepted as sent.

This is a stub of the contract, NOT the live Cortensor network.
Prints one PASS/FAIL line per check; exits 0 only when every check passes.
"""
from __future__ import annotations

import json
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from cortensor_router_stub import make_server  # noqa: E402
from quorum.cortensor_adapter import AdapterConfig, CortensorConsensusClient  # noqa: E402

PROMPT = "Cluster issues 1089, 1092, 1104 and state the shared root cause."
RESULTS: list[bool] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    RESULTS.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""), flush=True)


def _all_accepted(state) -> tuple[bool, str]:
    bad = [e for e in state.log if e["status"] != 200]
    return not bad, f"{len(state.log)} requests, {len(bad)} rejected" + (
        f": {bad[0]['path']} {bad[0]['error']}" if bad else "")


def _paths(state) -> list[str]:
    return [e["path"] for e in state.log]


def _client(url: str) -> CortensorConsensusClient:
    return CortensorConsensusClient(AdapterConfig(router_url=url, miners=3, timeout_s=5.0))


def _call(url: str, call_index: int = 1):
    return _client(url).run_consensus_call(
        call_index=call_index, claim_id=f"c{call_index}", cluster_name="auth",
        issue_numbers=[1089, 1092, 1104], prompt=PROMPT)


def case_agree() -> None:
    srv, st, url = make_server(mode="agree")
    try:
        r = _call(url)
        check("agree: status VERIFIED", r.status == "VERIFIED", r.status)
        check("agree: 3 votes from /api/v3/delegate",
              len(r.miners) == 3 and all(m.source == "cortensor_delegate" for m in r.miners),
              ",".join(m.miner_id for m in r.miners))
        check("agree: /validate verdict VALID conf 0.94",
              r.validate_verdict == "VALID" and r.validate_confidence == 0.94,
              f"{r.validate_verdict} {r.validate_confidence}")
        check("agree: wire = 3x v3/delegate + 1x v3/validate",
              _paths(st) == ["/api/v3/delegate"] * 3 + ["/api/v3/validate"], str(len(st.log)))
        rids = [e.get("body", {}).get("request_id", "") for e in st.log if e["path"] == "/api/v3/delegate"]
        check("agree: every v3 delegate carries a cor-del-* request_id",
              bool(rids) and all(str(r).startswith("cor-del-") for r in rids), f"{len(rids)} delegates")
        ok, d = _all_accepted(st)
        check("agree: every request matched the stub schema", ok, d)
    finally:
        srv.shutdown(); srv.server_close()


def case_split() -> None:
    srv, st, url = make_server(mode="split")
    try:
        r = _call(url)
        check("split: status UNVERIFIED", r.status == "UNVERIFIED", r.status)
        check("split: one retry round (3 + 3 delegates)", r.retried and
              _paths(st).count("/api/v3/delegate") == 6, f"retried={r.retried}")
        check("split: no /validate on a split vote", "/api/v3/validate" not in _paths(st))
        check("split: votes are real miner answers, not injected",
              all(m.source == "cortensor_delegate" for m in r.miners))
        ok, d = _all_accepted(st)
        check("split: every request matched the stub schema", ok, d)
    finally:
        srv.shutdown(); srv.server_close()


def case_validate_rejects() -> None:
    srv, st, url = make_server(mode="agree", validate_verdict="RETRY")
    try:
        r = _call(url)
        check("validate RETRY: agreed vote still held UNVERIFIED",
              r.status == "UNVERIFIED" and r.validate_verdict == "RETRY", r.status)
    finally:
        srv.shutdown(); srv.server_close()


def case_v1_compat() -> None:
    srv, st, url = make_server(mode="agree", v3_enabled=False)
    try:
        r = _call(url)
        p = _paths(st)
        check("v1 compat: v3 404 -> /api/v1/delegate + /api/v1/validate, VERIFIED",
              r.status == "VERIFIED" and p.count("/api/v1/delegate") == 3
              and p.count("/api/v1/validate") == 1 and r.validate_verdict == "VALID",
              f"{r.status} {r.validate_verdict}")
        v1 = [e for e in st.log if e["path"].startswith("/api/v1/")]
        check("v1 compat: every v1 request matched the stub schema",
              all(e["status"] == 200 for e in v1), f"{len(v1)} v1 requests")
    finally:
        srv.shutdown(); srv.server_close()


def case_pipeline_call7() -> None:
    from quorum.agent import run_digest
    srv, st, url = make_server(mode="agree", split_calls={7})
    try:
        with tempfile.TemporaryDirectory() as tmp:
            res = run_digest(repo="openminion/openminion", out_dir=Path(tmp),
                             adapter_config=AdapterConfig(router_url=url, miners=3, timeout_s=5.0),
                             approval_mode="deny", min_claims=10, offline_issues=True,
                             run_sdk_turn=False)
            rows = [json.loads(x) for x in Path(res["run_jsonl"]).read_text().splitlines() if x.strip()]
        by = {r["call_index"]: r for r in rows if "call_index" in r and "status" in r}
        c7 = by.get(7, {})
        others = [r["status"] for i, r in by.items() if i != 7]
        check("pipeline: 10-claim digest ran on the stub, no local fallback",
              res["completed_claims"] >= 10 and res["used_fallback"] is False,
              f"claims={res['completed_claims']}")
        check("pipeline: call 7 split -> retried -> UNVERIFIED",
              c7.get("status") == "UNVERIFIED" and c7.get("retried") is True, str(c7.get("status")))
        check("pipeline: all other calls VERIFIED",
              bool(others) and all(s == "VERIFIED" for s in others), f"{len(others)} calls")
        ok, d = _all_accepted(st)
        check("pipeline: every request matched the stub schema", ok, d)
    finally:
        srv.shutdown(); srv.server_close()


def _post(url: str, body: dict) -> tuple[int, str]:
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status, resp.read().decode()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode()


def case_schema_guard() -> None:
    srv, st, url = make_server()
    try:
        good = {"request_id": "x", "objective": "p", "input": {"kind": "text", "payload": "p"},
                "consensus": {"replicas": 1}, "policy": {"tier": "safe"}}
        code, _ = _post(url + "/api/v3/delegate", good)
        check("schema: well-formed v3 delegate -> 200", code == 200, str(code))
        bad_cases = {
            "missing objective": {k: v for k, v in good.items() if k != "objective"},
            "unknown field prompt": {**good, "prompt": "p"},
            "replicas as string": {**good, "consensus": {"replicas": "3"}},
        }
        for label, body in bad_cases.items():
            code, text = _post(url + "/api/v3/delegate", body)
            msg = json.loads(text).get("error", "")
            check(f"schema: {label} -> 400 + message", code == 400 and bool(msg), f"{code} {msg}")
    finally:
        srv.shutdown(); srv.server_close()


def main() -> int:
    print("Cortensor route proof against a local STUB of the router contract (not the live network)")
    for case in (case_agree, case_split, case_validate_rejects, case_v1_compat,
                 case_pipeline_call7, case_schema_guard):
        try:
            case()
        except Exception as exc:  # a crash is a failed check, not a silent pass
            check(f"{case.__name__}: ran without error", False, f"{type(exc).__name__}: {exc}")
    passed = sum(RESULTS)
    print(f"RESULT: {passed}/{len(RESULTS)} checks passed -> {'PASS' if passed == len(RESULTS) else 'FAIL'}")
    return 0 if RESULTS and all(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
