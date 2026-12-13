"""WIN6: MemoryBundle recall is used (status changes), and the doctor bootstrap probe guards the boot."""
from __future__ import annotations

from openminion.services.health.probes import probe_runtime_bootstrap

from quorum.agent import status_changes
from quorum.models import ConsensusResult


def _rec(claim_id: str, status: str) -> ConsensusResult:
    return ConsensusResult(call_index=1, claim_id=claim_id, cluster_name="c", prompt="p",
                           agreement_score=1.0, status=status)


def test_status_changes_flags_changed_and_new_claims() -> None:
    prior = {"cluster-a": "VERIFIED", "cluster-b": "FALLBACK"}
    line = status_changes(prior, [_rec("cluster-a", "UNVERIFIED"), _rec("cluster-b", "FALLBACK"), _rec("cluster-c", "VERIFIED")])
    assert "`cluster-a` VERIFIED -> UNVERIFIED" in line
    assert "cluster-b" not in line.split("new claims")[0]
    assert "new claims: `cluster-c`" in line


def test_status_changes_says_when_nothing_changed() -> None:
    assert status_changes({"cluster-a": "VERIFIED"}, [_rec("cluster-a", "VERIFIED")]) == \
        "no claim changed status (1 compared)."


def test_bootstrap_probe_reports_failure_with_remediation() -> None:
    def boom() -> dict:
        raise ValueError("bad provider")
    probe = probe_runtime_bootstrap(bootstrap_fn=boom, success_message="ok", failure_remediation="fix config")
    assert probe.status == "fail" and "bad provider" in probe.message and probe.remediation == "fix config"
