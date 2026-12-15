"""#1151 grant-expiry cases, run in both directions by tests/test_w7_patch_bundle.py.

Not collected by the normal run (no `test_` file name). The bundle test runs this file twice:
on the pristine 0.1.26 wheel the two grant-expiry cases must FAIL, and on a copy with
quorum-fixes.patch applied they must PASS. The third case is scope control for the
posted #1151 proposal (grant expiry only): it must PASS in both, because admission and the
payload timeout are not part of that proposal.

Follow-up beyond the posted proposal, not covered here or in the patch: recomputing the
remaining per-run payload timeout and rejecting runs after the absolute deadline.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from openminion import Agent
from openminion.api import handoff
from openminion.api.handoff import DelegatedMemoryReadRequest, subagent
from sophiagraph.models import MemoryNamespace

T0 = datetime(2030, 1, 1, tzinfo=timezone.utc)
DEADLINE_S = 10.2  # rounds up to an 11 s template timeout, as in the issue thread


class _Policy:
    def __init__(self) -> None:
        self.expires: list[datetime] = []

    def create_grant(self, grant) -> str:
        self.expires.append(datetime.fromisoformat(grant.expires_at))
        return f"grant-{len(self.expires)}"

    def revoke_grant(self, grant_id: str) -> None:
        pass


class _Runtime:
    def __init__(self) -> None:
        self.action_policy = _Policy()
        self.tools = None
        self.payloads: list[dict] = []

    def run_turn(self, *, payload, progress_callback=None, **kwargs):
        self.payloads.append(dict(payload))
        return {"body": "ok", "request_id": "fake"}

    def close(self) -> None:
        pass


def _run_at(monkeypatch, offsets: list[float], *, memory: bool = True):
    clock = [T0]

    class _Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return clock[0]

    monkeypatch.setattr(handoff, "datetime", _Clock)
    runtime = _Runtime()
    request = DelegatedMemoryReadRequest(
        namespaces=(MemoryNamespace(agent_id="parent", project_id="project", graph_id="main"),),
        workspace_ids=("workspace",), record_types=("fact",), max_results=3, max_context_tokens=256,
    ) if memory else None
    deadline = T0 + timedelta(seconds=DEADLINE_S)
    child = subagent(Agent(runtime=runtime, name="parent"), name="child", memory=request,
                     deadline_iso=deadline.isoformat())
    for offset in offsets:
        clock[0] = T0 + timedelta(seconds=offset)
        child.run("go")
    return runtime, deadline


def test_late_run_grant_expires_at_the_deadline_not_after(monkeypatch) -> None:
    """0.2 s left: the grant is capped at the deadline (0.1.26: +0.8 s past it)."""
    runtime, deadline = _run_at(monkeypatch, [10.0])
    assert runtime.action_policy.expires == [deadline]


def test_post_deadline_run_grant_is_created_already_expired(monkeypatch) -> None:
    """Runs at +0/+5/+11 s: every grant expires at the deadline, so the +11 s one is unusable
    (0.1.26: +0.8, +5.8, +11.8 s past the deadline, usable at +11 s)."""
    runtime, deadline = _run_at(monkeypatch, [0, 5, 11])
    assert runtime.action_policy.expires == [deadline] * 3
    assert runtime.action_policy.expires[-1] <= T0 + timedelta(seconds=11)


def test_admission_and_payload_timeout_stay_as_on_dev(monkeypatch) -> None:
    """Scope control: a post-deadline run is still admitted and the payload timeout is the one
    frozen at subagent() time, with or without memory (the posted proposal changes neither)."""
    for memory in (True, False):
        runtime, _ = _run_at(monkeypatch, [0, 5, 11], memory=memory)
        assert len(runtime.payloads) == 3
        assert {p.get("timeout_seconds", p.get("timeout")) for p in runtime.payloads} == {11}
