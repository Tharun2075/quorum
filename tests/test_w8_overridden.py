"""WIN8: a claim below the consensus threshold never reads TRIAGED or VERIFIED, with or without an operator override."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from quorum.agent import run_digest
from quorum.cortensor_adapter import AdapterConfig
from test_quorum import _CortensorContractHandler, _gated_ids, _start_server


@pytest.mark.parametrize("mode, expected", [("deny", "UNVERIFIED"), ("allow_once", "OVERRIDDEN")])
def test_sub_threshold_claim_never_triaged_or_verified(tmp_path: Path, mode: str, expected: str) -> None:
    srv, router_url = _start_server(_CortensorContractHandler)
    try:
        cfg = AdapterConfig(router_url=router_url, miners=3, timeout_s=5.0, inject_split_call=2)
        res = run_digest(repo="openminion/openminion", out_dir=tmp_path, adapter_config=cfg,
                         approval_mode=mode, min_claims=3, offline_issues=True, run_sdk_turn=False)
    finally:
        srv.shutdown()
        srv.server_close()
    recs = [json.loads(x) for x in Path(res["run_jsonl"]).read_text(encoding="utf-8").splitlines()]
    split = next(r for r in recs if r["call_index"] == 2)
    assert split["agreement_score"] < split["threshold"]
    assert split["approval_decision"] == mode
    assert split["status"] == expected
    # Every sub-threshold claim in the run: never VERIFIED, never FALLBACK.
    for r in recs:
        if r["agreement_score"] < r["threshold"] and r["status"] != "TIMEOUT":
            assert r["status"] in ("UNVERIFIED", "OVERRIDDEN"), r
    digest = Path(res["digest_md"]).read_text(encoding="utf-8")
    # The triage row for the split cluster is HOLD or OVERRIDE/HOLD, never TRIAGED.
    cname = split["cluster_name"]
    rows = [ln for ln in digest.splitlines() if ln.startswith("|") and cname in ln and "HOLD" in ln]
    tri = [ln for ln in digest.splitlines() if ln.startswith("|") and f"| {cname} |" in ln]
    for ln in tri:
        assert "TRIAGED" not in ln, ln
    if split["claim_id"] == f"cluster-{cname}":
        assert rows, f"no HOLD row for split cluster {cname}"
        if mode == "allow_once":
            assert any("OVERRIDE/HOLD" in ln for ln in rows)
    gated = (tmp_path / "gated_verified_digest.md").read_text(encoding="utf-8")
    assert split["claim_id"] not in _gated_ids(gated, "VERIFIED")


@pytest.mark.parametrize("stored_status", ["VERIFIED", "FALLBACK", "OVERRIDDEN"])
def test_replay_of_allow_once_split_reads_overridden(tmp_path: Path, stored_status: str) -> None:
    """Old records that stored an allowed split as VERIFIED/FALLBACK replay as OVERRIDDEN."""
    from quorum.cortensor_adapter import replay_consensus_record

    srv, router_url = _start_server(_CortensorContractHandler)
    try:
        cfg = AdapterConfig(router_url=router_url, miners=3, timeout_s=5.0, inject_split_call=2)
        res = run_digest(repo="openminion/openminion", out_dir=tmp_path, adapter_config=cfg,
                         approval_mode="allow_once", min_claims=3, offline_issues=True, run_sdk_turn=False)
    finally:
        srv.shutdown()
        srv.server_close()
    recs = [json.loads(x) for x in Path(res["run_jsonl"]).read_text(encoding="utf-8").splitlines()]
    split = dict(next(r for r in recs if r["call_index"] == 2), status=stored_status)
    assert replay_consensus_record(split).status == "OVERRIDDEN"
