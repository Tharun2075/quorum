"""Offline repros of the issues we filed in openminion/openminion.

Each test asserts the CURRENT (buggy) behaviour of installed openminion 0.1.26,
using the repro from the issue body. When upstream fixes an issue, its test
fails here and should be flipped to assert the fixed behaviour.

#1133 and #1134 are covered in tests/test_sdk_findings.py.
"""

from __future__ import annotations

import pytest
from pydantic import BaseModel

NOW = "2026-01-01T00:00:00+00:00"


class _NoArgs(BaseModel):
    pass


class _WatchArgs(BaseModel):
    target_id: str = ""


def test_issue_1131_tool_decorator_on_instance_method_never_binds_self() -> None:
    """#1131: `@tool` on an instance method hides `self` from the schema but never binds it."""
    from openminion import Agent
    from openminion.modules.tool.framework import derive_tool_specs
    from openminion.tools.decorator import tool

    class Shop:
        def __init__(self) -> None:
            self.stock = {"apple": 3}

        @tool(min_scope="READ_ONLY", idempotent=True)
        def lookup(self, item: str) -> int:
            """Return stock for an item."""
            return self.stock.get(item, 0)

    shop = Shop()
    Agent(tools=[shop.lookup])  # accepted at registration time
    spec = derive_tool_specs(shop.lookup.tool_family_spec())[0]
    assert list(spec.args_model.model_fields) == ["item"]
    with pytest.raises(TypeError, match="self"):
        spec.handler({"item": "apple"}, None)


def test_issue_1132_import_bundle_reports_items_but_stores_nothing() -> None:
    """#1132: import_bundle() returns a success-shaped result, takes no store, and its docs never say so."""
    from openminion import MemoryBundle
    from openminion.modules.memory.portability import import_bundle

    bundle = MemoryBundle(items=[{"text": "user likes tea"}], version="999-unknown")
    result = import_bundle(bundle)
    assert result["item_count"] == 1
    assert result["bundle_version"] == "999-unknown"  # unknown version accepted
    # Nothing tells the caller that items were not stored or where the applying path is.
    assert "import_bundle_snapshot" not in (import_bundle.__doc__ or "")


def _registry(*specs):
    from openminion.modules.tool.registry import ToolRegistry

    reg = ToolRegistry()
    for spec in specs:
        reg.add(spec)
    return reg


def test_issue_1137a_watch_target_mismatch_raises_out_of_execute_calls() -> None:
    """#1137 A: a watch-target denial escapes execute_calls and the sibling call never runs."""
    from openminion.modules.tool.base import ToolExecutionContext
    from openminion.modules.tool.contracts.provider_types import ProviderToolCall
    from openminion.modules.tool.registry.catalog import ToolSpec
    from openminion.modules.tool.errors import ToolRuntimeError

    reg = _registry(
        ToolSpec(name="watch_probe", args_model=_WatchArgs, min_scope="READ_ONLY",
                 handler=lambda args, ctx: {"seen": args.get("target_id")}),
        ToolSpec(name="ping", args_model=_NoArgs, min_scope="READ_ONLY",
                 handler=lambda args, ctx: {"pong": True}),
    )
    ctx = ToolExecutionContext(channel="cron", target="routine", session_id="s",
                               metadata={"watch_target_id": "T1"})
    calls = [ProviderToolCall(name="watch_probe", arguments={"target_id": "T2"}, id="c1"),
             ProviderToolCall(name="ping", arguments={}, id="c2")]
    with pytest.raises(ToolRuntimeError, match="does not match the bound target"):
        reg.execute_calls(calls, context=ctx)


def test_issue_1137b_failed_tool_execution_result_reported_as_ok() -> None:
    """#1137 B: a handler's own ToolExecutionResult(ok=False) comes back as ok=True."""
    from openminion.modules.tool.base import ToolExecutionContext, ToolExecutionResult
    from openminion.modules.tool.contracts.provider_types import ProviderToolCall
    from openminion.modules.tool.registry.catalog import ToolSpec

    def failing(args, ctx):
        return ToolExecutionResult(tool_name="fail_tool", ok=False, content="",
                                   verified=False, error="disk full")

    reg = _registry(ToolSpec(name="fail_tool", args_model=_NoArgs, min_scope="READ_ONLY",
                             handler=failing))
    ctx = ToolExecutionContext(channel="cli", target="t", session_id="s")
    r = reg.execute_calls([ProviderToolCall(name="fail_tool", arguments={}, id="c1")],
                          context=ctx).results[0]
    assert r.ok is True
    assert r.error == ""
    assert "result" in (r.data or {})


def _memory_service():
    from openminion.modules.memory.service.base import MemoryService
    from openminion.modules.memory.storage.memory import InMemoryMemoryStore

    return MemoryService(store=InMemoryMemoryStore())


def _record(record_id: str, content: str):
    from openminion.modules.memory.models import MemoryRecord

    return MemoryRecord(id=record_id, scope="project:p1", type="fact", content=content,
                        created_at=NOW, updated_at=NOW)


def test_issue_1138a_supersede_import_leaves_both_versions_active() -> None:
    """#1138 A: conflict_mode="supersede" on an exact-id conflict never supersedes the old record."""
    from openminion.modules.memory.portability.models import (
        MemoryBundleImportOptions,
        MemoryBundleSnapshot,
    )

    svc = _memory_service()
    svc._store.put(_record("mem_1", "old value"))
    res = svc.import_bundle_snapshot(
        MemoryBundleSnapshot(manifest={}, records=[_record("mem_1", "new value")]),
        MemoryBundleImportOptions(trust_mode="direct", conflict_mode="supersede"),
    )
    assert res.applied is True
    assert res.imported_records == 1
    assert res.conflicts == []
    assert svc._store.get("mem_1").superseded_by_id is None


def test_issue_1138b_full_export_empty_scopes_drops_candidates() -> None:
    """#1138 B: export with scopes=[] (all scopes) has no candidates; a one-scope export has them."""
    from openminion.modules.memory.portability.models import MemoryBundleExportOptions

    svc = _memory_service()
    svc._store.put(_record("mem_1", "v"))
    svc.stage_candidate(scope="project:p1", record_type="fact", title="t", content="pending fact")
    full = svc.export_bundle_snapshot(MemoryBundleExportOptions(scopes=[], include_candidates=True))
    scoped = svc.export_bundle_snapshot(
        MemoryBundleExportOptions(scopes=["project:p1"], include_candidates=True))
    assert len(full.records) == 1 and len(scoped.records) == 1
    assert len(full.candidates) == 0
    assert len(scoped.candidates) == 1


class _Amount(BaseModel):
    amount: int = 0


def test_issue_1150_ambiguous_handler_that_raises_is_invoked_twice() -> None:
    """#1150: a handler whose argument order is not resolved by name is called again with swapped arguments."""
    from openminion.modules.tool.base import ToolExecutionContext
    from openminion.modules.tool.contracts.provider_types import ProviderToolCall
    from openminion.modules.tool.registry.catalog import ToolSpec

    received: list[str] = []

    def transfer(arguments, runtime):  # neither name contains "ctx" or "context"
        received.append(type(arguments).__name__)
        raise ValueError("ledger write failed after debit")

    reg = _registry(ToolSpec(name="bank.transfer", args_model=_Amount, min_scope="READ_ONLY",
                             handler=transfer))
    ctx = ToolExecutionContext(channel="console", target="test", session_id="tests-double-invoke")
    result = reg.execute_calls(
        [ProviderToolCall(id="c1", name="bank.transfer", arguments={"amount": 5})], context=ctx
    ).results[0]
    assert len(received) == 2  # second call has the arguments swapped
    assert received[0] == "dict" and received[1] == "RuntimeContext"
    assert result.ok is False
    assert "ledger write failed" in (result.error or "")


class _GrantPolicy:
    """Records the expires_at of every grant the SDK asks the policy service to create."""

    def __init__(self) -> None:
        self.expires: list[str] = []
        self.revoked: list[str] = []

    def create_grant(self, grant) -> str:
        self.expires.append(grant.expires_at)
        return f"grant-{len(self.expires)}"

    def revoke_grant(self, grant_id: str) -> None:
        self.revoked.append(grant_id)


class _GrantRuntime:
    def __init__(self) -> None:
        self.action_policy = _GrantPolicy()
        self.tools = None
        self.calls = 0

    def run_turn(self, *, payload, progress_callback=None, **kwargs):
        self.calls += 1
        return {"body": "ok", "request_id": "fake"}

    def close(self) -> None:
        pass


def _grant_expiry_overshoot(monkeypatch, run_offsets: list[float]) -> list[float]:
    """Seconds by which each delegated-memory grant outlives the child's absolute deadline."""
    from datetime import datetime, timedelta, timezone

    from openminion import Agent
    from openminion.api import handoff
    from openminion.api.handoff import DelegatedMemoryReadRequest, subagent
    from sophiagraph.models import MemoryNamespace

    t0 = datetime(2030, 1, 1, tzinfo=timezone.utc)
    clock = [t0]

    class _Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return clock[0]

    monkeypatch.setattr(handoff, "datetime", _Clock)
    runtime = _GrantRuntime()
    parent = Agent(runtime=runtime, name="parent")
    memory = DelegatedMemoryReadRequest(
        namespaces=(MemoryNamespace(agent_id="parent", project_id="project", graph_id="main"),),
        workspace_ids=("workspace",), record_types=("fact",), max_results=3, max_context_tokens=256,
    )
    deadline = t0 + timedelta(seconds=10.2)
    child = subagent(parent, name="child", memory=memory, deadline_iso=deadline.isoformat())
    for offset in run_offsets:
        clock[0] = t0 + timedelta(seconds=offset)
        child.run("go")
    assert runtime.calls == len(run_offsets)  # a run after the deadline is still admitted
    return [(datetime.fromisoformat(e) - deadline).total_seconds()
            for e in runtime.action_policy.expires]


def test_issue_1151_delegated_memory_grant_outlives_the_absolute_deadline(monkeypatch) -> None:
    """#1151: the grant expires at now + the rounded-up timeout, not at the deadline (+0.8 s, then +11.8 s)."""
    over = _grant_expiry_overshoot(monkeypatch, [0, 11])
    assert over == pytest.approx([0.8, 11.8], abs=1e-6)


def test_issue_1151_late_run_grant_is_not_cut_to_the_remaining_time(monkeypatch) -> None:
    """#1151: a run with 0.2 s left still gets a grant for the full rounded-up 11 s (+10.8 s past the deadline)."""
    over = _grant_expiry_overshoot(monkeypatch, [10.0])
    assert over == pytest.approx([10.8], abs=1e-6)


def test_1151_body_frozen_timeout_not_covered_by_the_revised_proposal(monkeypatch) -> None:
    """#1151 body repro (not covered by the revised grant-expiry-only proposal, so it keeps passing with the patch)."""
    from datetime import datetime, timedelta, timezone

    from openminion import Agent
    from openminion.api import handoff
    from openminion.api.handoff import subagent

    t0 = datetime(2030, 1, 1, tzinfo=timezone.utc)

    class _Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return t0

    monkeypatch.setattr(handoff, "datetime", _Clock)
    runtime = _GrantRuntime()
    child = subagent(Agent(runtime=runtime, name="parent"), name="child",
                     deadline_iso=(t0 + timedelta(seconds=100)).isoformat())
    assert child.subagent_context.timeout_seconds == 100  # frozen when subagent() is called


def test_issue_1152_judge_phase_hint_filter_drops_available_memory_refs() -> None:
    """#1152: the judge phase lets `_llm_call_id` through but drops `available_memory_refs`."""
    from openminion.modules.brain.runtime.context import _is_phase_hint_allowed

    assert _is_phase_hint_allowed(purpose="judge", key="_llm_call_id") is True
    assert _is_phase_hint_allowed(purpose="judge", key="available_memory_refs") is False
