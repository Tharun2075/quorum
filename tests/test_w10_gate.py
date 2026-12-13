"""Per-claim gate and live issue source.

The gated digest is written per claim: VERIFIED and OVERRIDDEN rows are written (OVERRIDDEN marked as an
operator override), every other status is held in held_claims.md and never shown as settled.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

import quorum.agent as qagent
import quorum.github_issues as gi
from quorum.models import ConsensusResult


def _rec(i: int, status: str) -> ConsensusResult:
    return ConsensusResult(
        call_index=i, claim_id=f"claim-{i}", cluster_name="all", issue_numbers=[1000 + i],
        prompt="p", agreement_score=0.9 if status == "VERIFIED" else 0.33, status=status,
        agreed_text=f"text {i}",
    )


def _callback(records: list[ConsensusResult]):
    runtime = SimpleNamespace(action_policy=SimpleNamespace(check=lambda inv, ctx: SimpleNamespace(decision="REQUIRE_CONFIRM")))
    args = {"filename": "gated_verified_digest.md", "content": qagent._gated_content(records)}
    decisions: list[dict[str, Any]] = []
    cb = qagent._make_write_approval_callback(runtime=runtime, records=records, pctx={},
                                              decisions=decisions, expected_args=args)
    return cb, args


def test_mixed_run_writes_8_rows_and_holds_2(tmp_path: Path) -> None:
    records = [_rec(i, "VERIFIED") for i in range(1, 9)] + [_rec(9, "UNVERIFIED"), _rec(10, "TIMEOUT")]
    content = qagent._gated_content(records)
    rows = [ln for ln in content.splitlines() if ln.startswith("- [")]
    assert len(rows) == 8 and all(ln.startswith("- [VERIFIED] ") for ln in rows)
    assert "claim-9" not in content and "claim-10" not in content
    assert "2 claim(s) held for review" in content
    assert qagent._write_held_claims(tmp_path, records) == 2
    held = (tmp_path / qagent.HELD_CLAIMS_FILENAME).read_text(encoding="utf-8")
    assert "[UNVERIFIED: held] claim-9" in held and "[TIMEOUT: held] claim-10" in held
    cb, args = _callback(records)
    assert cb("write_issue_digest", args, "apr-1") is True


def test_all_split_run_writes_zero_rows(tmp_path: Path) -> None:
    records = [_rec(i, "UNVERIFIED") for i in range(1, 5)]
    written, held = qagent._gate_rows(records)
    assert written == [] and len(held) == 4
    cb, args = _callback(records)
    assert cb("write_issue_digest", args, "apr-1") is False
    assert qagent._write_held_claims(tmp_path, records) == 4


@pytest.mark.parametrize("status", ["UNVERIFIED", "TIMEOUT", "FALLBACK"])
def test_held_rows_never_read_as_verified(tmp_path: Path, status: str) -> None:
    records = [_rec(1, "VERIFIED"), _rec(2, status)]
    qagent._write_held_claims(tmp_path, records)
    held = (tmp_path / qagent.HELD_CLAIMS_FILENAME).read_text(encoding="utf-8")
    assert "[VERIFIED" not in held and "claim-1" not in held
    assert "claim-2" not in qagent._gated_content(records)


def test_nothing_held_removes_stale_held_file(tmp_path: Path) -> None:
    (tmp_path / qagent.HELD_CLAIMS_FILENAME).write_text("stale\n", encoding="utf-8")
    assert qagent._write_held_claims(tmp_path, [_rec(1, "VERIFIED")]) == 0
    assert not (tmp_path / qagent.HELD_CLAIMS_FILENAME).exists()


def test_held_reason_never_claims_a_false_comparison(tmp_path: Path) -> None:
    rec = _rec(1, "UNVERIFIED")
    rec.agreement_score, rec.disagreement_reason = 0.85, "issue-ID set mismatch"
    qagent._write_held_claims(tmp_path, [rec])
    text = (tmp_path / qagent.HELD_CLAIMS_FILENAME).read_text(encoding="utf-8")
    assert "0.85 >= threshold" in text and "held because issue-ID set mismatch" in text
    assert "0.85 <" not in text


def test_overridden_row_is_marked_not_verified() -> None:
    content = qagent._gated_content([_rec(1, "VERIFIED"), _rec(2, "OVERRIDDEN")])
    assert "- [OVERRIDDEN: operator allow_once, not consensus-verified] claim-2" in content
    assert "[VERIFIED] claim-2" not in content


def test_live_fetch_failure_raises_never_falls_back(monkeypatch: pytest.MonkeyPatch) -> None:
    def boom(*a: Any, **k: Any) -> Any:
        raise subprocess.CalledProcessError(1, a[0])

    monkeypatch.setattr(gi.subprocess, "run", boom)
    with pytest.raises(gi.LiveIssueFetchError):
        gi.fetch_issues_with_meta("openminion/openminion", limit=5)


def test_live_fetch_records_github_api_source(monkeypatch: pytest.MonkeyPatch) -> None:
    raw = [{"number": 7, "title": "bug: x", "body": "b", "labels": [], "url": "https://github.com/o/r/issues/7",
            "createdAt": "2026-12-01T00:00:00Z", "updatedAt": "2026-12-02T00:00:00Z", "comments": []}]
    calls: list[list[str]] = []

    def fake_run(cmd: list[str], **k: Any) -> Any:
        calls.append(cmd)
        return SimpleNamespace(stdout=json.dumps(raw), returncode=0)

    monkeypatch.setattr(gi.subprocess, "run", fake_run)
    issues, meta = gi.fetch_issues_with_meta("openminion/openminion", limit=5)
    assert calls and calls[0][:3] == ["gh", "issue", "list"]
    assert meta["source"] == "github_api" and meta["fetched_at"].endswith("Z")
    assert meta["issue_numbers"] == [7] and meta["query"].startswith("gh issue list --repo openminion/openminion")
    assert [i.number for i in issues] == [7]
