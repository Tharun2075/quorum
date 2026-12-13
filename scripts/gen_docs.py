#!/usr/bin/env python3
"""Fill every number in the docs from the evidence files and the code.

    python scripts/gen_docs.py           # rewrite README, STATUS, BUILDING_BLOCKS_TESTED, the patch docs, docs/index.html
    python scripts/gen_docs.py --check   # exit 1 if any doc drifted from the evidence

Sources: evidence/run.jsonl, evidence/sdk_events.json, evidence/digest.json, the live-local-* run
folders, evidence/verify_run.txt (written by scripts/verify.sh) and the src/ code (SDK file:line table).
"""
from __future__ import annotations

import ast
import collections
import difflib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EV = ROOT / "evidence"
SID = r"quorum-[0-9a-f]{10}"
DATE = r"\d{4}-\d\d-\d\d"


# ---------------------------------------------------------------- facts

# Recorded runs before 2026-12-13 named the parent's own summary event handoff.fallback_direct.
_LEGACY_EVENT = {"handoff.fallback_direct": "handoff.parent_direct"}

def _run(folder: Path) -> dict:
    digest = json.loads((folder / "digest.json").read_text())
    sdk = json.loads((folder / "sdk_events.json").read_text())
    by_call: dict[int, dict] = {}
    for line in (folder / "run.jsonl").read_text().splitlines():
        if line.strip():
            rec = json.loads(line)
            by_call[rec["call_index"]] = rec
    recs = [by_call[k] for k in sorted(by_call)]
    cnt = collections.Counter(r["status"] for r in recs)
    events = collections.Counter(_LEGACY_EVENT.get(k, k) for k in (e.get("event", e.get("type")) for e in sdk["events"]))
    dupes = sum(n - 1 for n in collections.Counter(r["claim_id"] for r in recs).values())
    return {
        "sid": digest["session_id"], "date": digest["generated_at"][:10], "recs": recs,
        "n": len(recs), "V": cnt["VERIFIED"], "U": cnt["UNVERIFIED"], "F": cnt["FALLBACK"],
        "T": cnt["TIMEOUT"], "sdk": sdk, "summary": sdk["summary"], "events": events, "dupes": dupes,
    }


def _tests() -> dict:
    text = (EV / "verify_run.txt").read_text()
    m = re.search(r"(\d+) passed", text)
    d = re.search(rf"date: ({DATE})", text)
    if not m or not d:
        raise SystemExit("evidence/verify_run.txt has no 'N passed' / 'date:' line. Fix: run ./scripts/verify.sh")
    return {"passed": int(m.group(1)), "date": d.group(1)}


def _label(output) -> str:
    if isinstance(output, dict):
        return str(output.get("label") or output.get("cluster") or "")
    try:
        data = json.loads(output)
        if isinstance(data, dict):
            return str(data.get("label") or data.get("cluster") or "")
    except (TypeError, ValueError):
        pass
    m = re.search(r'"label"\s*:\s*"([^"]+)"', str(output))
    return m.group(1) if m else str(output)[:40]


# ---------------------------------------------------------------- SDK file:line

def _lines(rel: str) -> list[str]:
    return (ROOT / rel).read_text().splitlines()


def _func(rel: str, name: str) -> tuple[int, int]:
    for node in ast.walk(ast.parse((ROOT / rel).read_text())):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name:
            start = min([d.lineno for d in node.decorator_list] + [node.lineno])
            return start, node.end_lineno
    raise SystemExit(f"{rel}: no function {name}. Fix: update the SDK anchor in scripts/gen_docs.py")


def _span(rel: str, start_pat: str, end_pat: str, after: str | None = None) -> tuple[int, int]:
    lines = _lines(rel)
    s = next((i for i, l in enumerate(lines) if re.search(start_pat, l)), None)
    if s is None:
        raise SystemExit(f"{rel}: no line matches {start_pat!r}. Fix: update the SDK anchor in scripts/gen_docs.py")
    k = s
    if after:
        k = next(i for i in range(s, len(lines)) if re.search(after, lines[i]))
    e = next((i for i in range(k, len(lines)) if re.search(end_pat, lines[i])), None)
    if e is None:
        raise SystemExit(f"{rel}: no line matches {end_pat!r} after line {s + 1}")
    return s + 1, e + 1


AGENT, TOOLS, ADAPTER = "src/quorum/agent.py", "src/quorum/tools.py", "src/quorum/cortensor_adapter.py"


def sdk_ranges() -> dict[str, list[tuple[str, int, int, tuple[str, ...]]]]:
    """Row key -> [(file, start, end, symbols the range must contain)]."""
    fetch = _func(TOOLS, "fetch_openminion_issues")
    consensus = _func(TOOLS, "quorum_consensus_call")
    gate_a = _func(AGENT, "_gated_write")
    gate_b = _func(AGENT, "_make_write_approval_callback")
    return {
        "apiruntime": [(AGENT, *_span(AGENT, r"booted\[\"runtime\"\] = APIRuntime\.from_config_path\(", r"^\s*}\s*,?\s*$",
                                      after=r'"runtime_mode"'), ("APIRuntime", "runtime_posture"))],
        "handoff": [(AGENT, *_span(AGENT, r"cluster_handoff = Handoff\(",
                                   r'sdk_turn_summary\["subagent_output"\] = cluster_summaries'), ("Handoff",))],
        "tools": [(TOOLS, fetch[0], consensus[1], ("fetch_openminion_issues", "quorum_consensus_call")),
                  (AGENT, *_span(AGENT, r"fetch_batch = runtime\.tools\.execute_calls\(",
                                 r'sdk_turn_summary\["tools_executed_count"\] \+= 1'), ("execute_calls",))],
        "policy": [(TOOLS, *_func(TOOLS, "write_issue_digest"), ("write_issue_digest", "WRITE_SAFE")),
                   (AGENT, gate_a[0], gate_b[1], ("approval",))],
        "resume": [(AGENT, *_func(AGENT, "resume_digest"), ("resume_digest",))],
        "memory": [(AGENT, *_span(AGENT, r"if memory_path\.exists\(\):", r"import_bundle\(prior_bundle"),
                    ("load_bundle", "import_bundle")),
                   (AGENT, *_span(AGENT, r"existing_items: list", r"save_bundle\(bundle, memory_path\)"),
                    ("save_bundle",))],
        "diag": [(ADAPTER, *_func(ADAPTER, "_call_cortensor_delegate_once"), ("ProviderError",))],
    }


def check_ranges(ranges) -> list[str]:
    bad = []
    for key, items in ranges.items():
        for rel, s, e, must in items:
            text = "\n".join(_lines(rel)[s - 1:e])
            bad += [f"{key}: {rel}#L{s}-L{e} lacks {sym}" for sym in must if sym not in text]
    return bad


def _cite(items) -> str:
    return ", ".join(f"[`{rel}#L{s}-L{e}`]({rel}#L{s}-L{e})" for rel, s, e, _ in items)


# ---------------------------------------------------------------- blocks

def block_calls(main) -> str:
    rows = ["| Call | Claim | Status | Score | Priority (votes) | Retried | Approval |",
            "|---:|---|---|---:|---|---|---|"]
    for r in main["recs"]:
        rows.append(f"| {r['call_index']} | `{r['claim_id']}` | {r['status']} | {r['agreement_score']:.2f} | "
                    f"{r.get('priority')} ({r.get('priority_votes')}) | {'yes' if r.get('retried') else 'no'} | "
                    f"`{r.get('approval_decision')}` |")
    return "\n".join(rows)


def block_sdk(main, gated, write, resume, ranges) -> str:
    two = _run(EV / "live-local-tworun" / "run2")
    evs = two["sdk"]["events"]
    mem_loaded = next(e for e in evs if e.get("event") == "memory.loaded")
    probe = next(e for e in evs if e.get("event") == "diagnostics.probe")
    line = next(l for l in (EV / "live-local-tworun" / "run2" / "digest.md").read_text().splitlines() if "Changed since last run" in l)
    changed = line.count(" -> ")
    n_over = json.loads((EV / "live-local-tworun" / "run2" / "digest.json").read_text())["overridden_count"]
    s = main["summary"]
    boot = next(e for e in main["sdk"]["events"] if e.get("event", e.get("type")) == "apiruntime.booted")
    boot_ts = boot["timestamp"][:19] + "Z"
    mode = (s.get("runtime_posture") or {}).get("runtime_mode", "brain")
    grant = next(e["grant_id"] for e in write["sdk"]["events"]
                 if e.get("event", e.get("type")) == "tool.approval_allowed_and_written")
    gated_file = (EV / "live-local-gated" / "gated_verified_digest.md").exists()
    ev = f"[evidence/sdk_events.json](evidence/sdk_events.json)"
    rows = [
        f"| OpenMinion 0.1 Building Block | How It Drives the Digest Workflow | Exact Call-Site `file:line` & Evidence | Live event ({ev}, session `{main['sid']}`) |",
        "|---|---|---|---|",
        f"| `APIRuntime` & `runtime_posture` | Boots SQLite, `PolicyCtl`, and {s['tool_inventory_count']}-tool inventory (`runtime_mode: \"{mode}\"`) | {_cite(ranges['apiruntime'])} · {ev} | `apiruntime.booted` at {boot_ts} (no run id on this event) |",
        f"| `subagent` & `Handoff` execution | Executes `worker_subagent.run()` inside isolated `SubagentRunContext` to produce typed `IssueClusterSummary` embedded in `digest.md` | {_cite(ranges['handoff'])} · [evidence/digest.md](evidence/digest.md) | `{main['events']['handoff.dispatched']}` `handoff.dispatched` (parent + child run ids), `{main['events']['handoff.parent_direct']}` `handoff.parent_direct` |",
        f"| `ToolRegistry.execute_calls` (`READ_ONLY`) | Drives `fetch_openminion_issues` + all {main['n']} `quorum_consensus_call` calls (`tools_executed_count: {s['tools_executed_count']}`) through OpenMinion's `ToolRegistry` | {_cite(ranges['tools'])} | `tool.executed` ({main['events']['tool.executed']} events) |",
        f"| `PolicyCtl` approval gate, refused (`WRITE_SAFE + dangerous`) | Checks `write_issue_digest`; only the gated `gated_verified_digest.md` write needs every claim VERIFIED. Here {gated['V']} VERIFIED and {gated['U']} UNVERIFIED, so it refuses that file; `digest.md` is still written, with the unverified claims stamped `UNVERIFIED` | {_cite(ranges['policy'])} | [evidence/live-local-gated/](evidence/live-local-gated/): `gated_write_permitted: {str(gated['summary']['gated_write_permitted']).lower()}`, {'a' if gated_file else 'no'} `gated_verified_digest.md`; per-claim deny record `decision: rejected`, `file_written: false` |",
        f"| `PolicyCtl` approval gate, allowed | Same check with {write['V']}/{write['n']} VERIFIED claims: `REQUIRE_CONFIRM` becomes `ALLOW` and the gated file is written | same call sites | [evidence/live-local-gated-write/](evidence/live-local-gated-write/): event `tool.approval_allowed_and_written`, grant `{grant[:8]}…`, [gated_verified_digest.md](evidence/live-local-gated-write/gated_verified_digest.md), `gated_write_permitted: {str(write['summary']['gated_write_permitted']).lower()}` |",
        f"| Durable Sessions & `quorum resume` | Restores `APIRuntime`, `plan.json`, `run.jsonl`, and `MemoryBundle`, then finishes claims `k+1..N` via `ToolRegistry.execute_calls` without duplication | {_cite(ranges['resume'])} | **Live:** [evidence/live-local-resume/](evidence/live-local-resume/), session `{resume['sid']}`, paused after 5 claims then `quorum resume --sdk-turn`: `session_resumed: {str(resume['summary']['session_resumed']).lower()}`, {resume['n']} claims, `{resume['dupes']}` duplicate `claim_id`s |",
        f"| `MemoryBundle` (`load_bundle`, `export_bundle`, `save_bundle`, `import_bundle`) | Persists weekly digest counts across sessions and recalls prior run metadata | {_cite(ranges['memory'])} | **Local run** (three distinct local open models, not the live router): [evidence/live-local-tworun/](evidence/live-local-tworun/), run 1 `memory.saved`, run 2 session `{two['sid']}` `memory.loaded` (run 1's {mem_loaded['prior_claim_statuses']} claim statuses) then `memory.saved`; its {n_over} split claims replayed with `allow_once` are `OVERRIDDEN`, and its digest lists {changed} cluster(s) whose status changed |",
        f"| Diagnostics & Error Contracts (`ProviderError`, `TurnTimeoutError`, `doctor --check-turn --json`) | Bounds router outages (`FALLBACK`) and turn timeouts (`TIMEOUT`), backed by committed `openminion doctor` output (`27` checks) | {_cite(ranges['diag'])} · [evidence/doctor_check_turn.json](evidence/doctor_check_turn.json) | **Local run:** `diagnostics.probe` `{probe['id']}` = `{probe['status']}` in both runs of [evidence/live-local-tworun/](evidence/live-local-tworun/); doctor output: [evidence/doctor_check_turn.json](evidence/doctor_check_turn.json) |",
    ]
    return "\n".join(rows)


def block_split(main) -> str:
    split = sorted((r for r in main["recs"] if r["status"] == "UNVERIFIED"),
                   key=lambda r: (bool((r.get("replay_inputs") or {}).get("injected_split")), -r["call_index"]))[0]
    groups: dict[str, list[str]] = collections.defaultdict(list)
    for m in split.get("miners") or []:
        groups[_label(m.get("output"))].append(f"`{m.get('model')}`")
    parts = [f"{' and '.join(ms)} label{'s' if len(ms) == 1 else ''} the claim `{lab}`" for lab, ms in
             sorted(groups.items(), key=lambda kv: -len(kv[1]))]
    return "\n".join([
        "| Step | What happened | Evidence |",
        "|---|---|---|",
        f"| 1. Ask 3 miners | {'; '.join(parts)} | `run.jsonl` call {split['call_index']} `miners` |",
        f"| 2. Split | `{split.get('disagreement_reason')}` | `disagreement_reason` |",
        f"| 3. Retry once | asked all 3 miners again; still below threshold | `retried: {str(bool(split.get('retried'))).lower()}`, `retry_miners` |",
        f"| 4. Deny | OpenMinion PolicyCtl says `REQUIRE_CONFIRM`; operator answer `{split.get('approval_decision')}`; only the gated `gated_verified_digest.md` write (`write_issue_digest`, `WRITE_SAFE`) is blocked; `digest.md` is still written with this claim stamped `UNVERIFIED` | `approval_decision: {split.get('approval_decision')}`, `approval_id: {split.get('approval_id')}` |",
        f"| 5. UNVERIFIED | claim published as `UNVERIFIED` with all 3 miner outputs attached; `digest.md` is still written, with this claim stamped `UNVERIFIED` | `status: {split['status']}`, [evidence/digest.md](evidence/digest.md) |",
    ]), split


# ---------------------------------------------------------------- render

def facts() -> dict:
    main = _run(EV)
    return {"main": main, "gated": _run(EV / "live-local-gated"), "write": _run(EV / "live-local-gated-write"),
            "resume": _run(EV / "live-local-resume"), "tests": _tests()}


def _subs(f) -> dict[str, list[tuple[str, str]]]:
    m, g, w, r, t = f["main"], f["gated"], f["write"], f["resume"], f["tests"]
    disp, fb = m["events"]["handoff.dispatched"], m["events"]["handoff.parent_direct"]
    first = next(e for e in m["sdk"]["events"] if e.get("event", e.get("type")) == "handoff.dispatched")
    grant = next(e["grant_id"] for e in w["sdk"]["events"]
                 if e.get("event", e.get("type")) == "tool.approval_allowed_and_written")
    _, split = block_split(m)
    common = [
        (r"`\d+` VERIFIED, `\d+` UNVERIFIED, `\d+` FALLBACK, `\d+` TIMEOUT",
         f"`{m['V']}` VERIFIED, `{m['U']}` UNVERIFIED, `{m['F']}` FALLBACK, `{m['T']}` TIMEOUT"),
        (r"`\d+` `handoff\.dispatched`", f"`{disp}` `handoff.dispatched`"),
        (r"`\d+` `handoff\.parent_direct`", f"`{fb}` `handoff.parent_direct`"),
        (r"`tools_executed_count: \d+`", f"`tools_executed_count: {m['summary']['tools_executed_count']}`"),
        (rf"`quorum resume {SID}", f"`quorum resume {r['sid']}"),
    ]
    optional = {pat for pat, _ in common}
    return optional, {
        "README.md": common + [
            (rf"recorded local run `{SID}` on {DATE}", f"recorded local run `{m['sid']}` on {m['date']}"),
            (r"\d+ claims, (?=`\d+` VERIFIED, `\d+` UNVERIFIED, `\d+` FALLBACK)", f"{m['n']} claims, "),
            (r"Call \d+ \(`[^`]+`\) split on its own", f"Call {split['call_index']} (`{split['claim_id']}`) split on its own"),
            (r"^## Call \d+: split", f"## Call {split['call_index']}: split"),
            (rf"Per-call table for the local run \(`{SID}`\)", f"Per-call table for the local run (`{m['sid']}`)"),
            (r"\(\d+ claims, `\d+` VERIFIED, `\d+` UNVERIFIED\): `gated_write_permitted: \w+`",
             f"({g['n']} claims, `{g['V']}` VERIFIED, `{g['U']}` UNVERIFIED): `gated_write_permitted: {str(g['summary']['gated_write_permitted']).lower()}`"),
            (r"\(\d+ claims, `\d+/\d+` VERIFIED, `--stop-after", f"({w['n']} claims, `{w['V']}/{w['n']}` VERIFIED, `--stop-after"),
            (r"grant `[0-9a-f-]{36}`", f"grant `{grant}`"),
            (rf"\(session `{SID}`\): the digest was paused", f"(session `{r['sid']}`): the digest was paused"),
            (r"`\d+` claims, `\d+` duplicate `claim_id`s, `\d+` VERIFIED, `\d+` UNVERIFIED",
             f"`{r['n']}` claims, `{r['dupes']}` duplicate `claim_id`s, `{r['V']}` VERIFIED, `{r['U']}` UNVERIFIED"),
            (r"`session_resumed: true`, \d+ parent turns", f"`session_resumed: true`, {r['summary'].get('parent_turns')} parent turns"),
            (r"^### Handoff: `\d+` dispatched", f"### Handoff: `{disp}` dispatched"),
            (r"parent `[0-9a-f]{32}`, child `[0-9a-f]{32}`", f"parent `{first['parent_run_id']}`, child `{first['child_run_id']}`"),
            (rf"`pytest -q` \(`\d+ passed`, {DATE}\)", f"`pytest -q` (`{t['passed']} passed`, {t['date']})"),
            (r"the full suite is now \d+ tests", f"the full suite is now {t['passed']} tests"),
        ],
        "STATUS.md": common + [
            (rf"-> \*\*\d+ passed\*\* \(`{DATE}`\)", f"-> **{t['passed']} passed** (`{t['date']}`)"),
            (rf"headline local run `{SID}`", f"headline local run `{m['sid']}`"),
            (rf"`handoff\.dispatched` in run `{SID}`", f"`handoff.dispatched` in run `{m['sid']}`"),
            (rf"Multi-Model Digest \(`{SID}`", f"Multi-Model Digest (`{m['sid']}`"),
            (r"Completed `\d+/\d+` claims", f"Completed `{m['n']}/{m['n']}` claims"),
        ],
        "BUILDING_BLOCKS_TESTED.md": common + [
            (r"all `\d+` claims with `\d+` duplicate `claim_id`s \(`\d+` VERIFIED, `\d+` UNVERIFIED\)",
             f"all `{r['n']}` claims with `{r['dupes']}` duplicate `claim_id`s (`{r['V']}` VERIFIED, `{r['U']}` UNVERIFIED)"),
            (rf"Run `{SID}`: `\d+` `handoff", f"Run `{m['sid']}`: `{disp}` `handoff"),
        ],
    }


# ---------------------------------------------------------------- issue anchors (one table for every doc)

PATCH = ROOT / "docs" / "patches" / "upstream" / "quorum-fixes.patch"
ANCHOR_DOCS = ("README.md", "STATUS.md", "BUILDING_BLOCKS_TESTED.md",
               "docs/patches/upstream/README.md", "docs/UPSTREAM_ISSUE_AND_FIX.md")
_ISSUE = "https://github.com/openminion/openminion/issues/"
_UT, _SF = "tests/test_upstream_issues.py", "tests/test_sdk_findings.py"
# (issue, file under src/openminion/, symbol that must sit on the anchor line, test that pins the bug, what the fix does)
ANCHOR_SPEC = [
    ("#1131", "tools/decorator.py", "def tool(", f"{_UT}::test_issue_1131_tool_decorator_on_instance_method_never_binds_self", "binds `self` for methods"),
    ("#1131", "tools/decorator.py", "def _wrap(", f"{_UT}::test_issue_1131_tool_decorator_on_instance_method_never_binds_self", "binds `self` for methods"),
    ("#1132", "modules/memory/portability/bundle.py", "bundle.version", f"{_UT}::test_issue_1132_import_bundle_reports_items_but_stores_nothing", "`imported: False`, rejects unknown version"),
    ("#1133", "base/config/providers.py", "session_id: int = 1", f"{_SF}::test_finding_cortensor_default_session_id_1_false_passes_probe", "default `session_id` 1 -> 0"),
    ("#1133", "base/config/parser/providers.py", '"session_id": (_KIND_INT, 1)', f"{_SF}::test_finding_cortensor_default_session_id_1_false_passes_probe", "default `session_id` 1 -> 0"),
    ("#1134", "api/runtime.py", "def llm(", f"{_SF}::test_finding_api_runtime_lacks_context_manager_protocol", "adds `__enter__`/`__exit__` above this line"),
    ("#1137", "modules/tool/runtime/registry_toolspec.py", "def _tool_result_from_payload(", f"{_UT}::test_issue_1137b_failed_tool_execution_result_reported_as_ok", "(B) keeps a handler's failed result"),
    ("#1137", "modules/tool/runtime/registry_toolspec.py", "enforce_watch_target_binding(", f"{_UT}::test_issue_1137a_watch_target_mismatch_raises_out_of_execute_calls", "(A) denial becomes an `ok=False` result"),
    ("#1138", "modules/memory/portability/merger.py", '"normalized_key_conflict"', f"{_UT}::test_issue_1138a_supersede_import_leaves_both_versions_active", "(A) exact-id conflict supersedes"),
    ("#1138", "modules/memory/portability/merger.py", "supersede_by_contradiction(", f"{_UT}::test_issue_1138a_supersede_import_leaves_both_versions_active", "(A) exact-id conflict supersedes"),
    ("#1138", "modules/memory/portability/service.py", "if not include_candidates:", f"{_UT}::test_issue_1138b_full_export_empty_scopes_drops_candidates", "(B) `scopes=[]` exports all candidates"),
    ("F2", "modules/llm/providers/cortensor/adapter.py", 'return f"{normalized}/chat/completions"', f"{_SF}::test_finding_cortensor_openai_chat_url_retains_api_v2_prefix", "drops the `/api/v2` prefix"),
    ("F3", "services/runtime/ingress/types.py", "def stream(", f"{_SF}::test_finding_runtime_turn_handle_stream_ignores_default_timeout_s", "passes the default `timeout_s`"),
]
_FINDING = {"F2": "Finding 2 (confirms [#967](" + _ISSUE + "967))", "F3": "Finding 3 (confirms [#872](" + _ISSUE + "872))"}


def patch_hunks(patch: Path = PATCH) -> dict[str, list[tuple[int, list[str]]]]:
    """{path under src/openminion/: [(old start, [old lines of the hunk])]} from the diff --git / @@ headers."""
    hunks: dict[str, list[tuple[int, list[str]]]] = collections.defaultdict(list)
    rel, cur = None, None
    for line in patch.read_text().splitlines():
        if m := re.match(r"diff --git a/src/openminion/(\S+) b/", line):
            rel, cur = m.group(1), None
        elif m := re.match(r"@@ -(\d+)(?:,(\d+))? \+\d+(?:,\d+)? @@", line):
            cur = []
            hunks[rel].append((int(m.group(1)), cur))
        elif cur is not None and line[:1] in (" ", "-"):
            cur.append(line[1:])
    return hunks


def anchor_rows(patch: Path = PATCH) -> list[dict]:
    """Each issue's file:line in the ORIGINAL 0.1.26 file: the old-side line inside a patch hunk holding the symbol."""
    hunks, rows = patch_hunks(patch), []
    for issue, rel, symbol, test, what in ANCHOR_SPEC:
        hit = [(start, i) for start, old in hunks.get(rel, []) for i, text in enumerate(old) if symbol in text]
        if not hit:
            raise SystemExit(f"anchor {issue} `{symbol}` is in no hunk of {rel} in {patch.name}. "
                             "Fix: update ANCHOR_SPEC in scripts/gen_docs.py to a symbol inside the hunk")
        start, i = hit[0]
        hunk = next(f"-{s},{len(o)}" for s, o in hunks[rel] if s == start)
        rows.append({"issue": issue, "rel": rel, "symbol": symbol, "line": start + i, "hunk": hunk,
                     "test": test, "what": what})
    return rows


def block_anchors(rows) -> str:
    out = ["| Issue | Symbol | `file:line` in openminion 0.1.26 | Fix status | Test that pins the bug |",
           "|---|---|---|---|---|"]
    for r in rows:
        n = r["issue"].lstrip("#")
        issue = _FINDING.get(r["issue"]) or f"[{r['issue']}]({_ISSUE}{n})"
        per = (f"`issue-{n}.diff`" if (PATCH.parent / f"issue-{n}.diff").exists() else
               "hunk in `openminion-0.1.26-fixes.patch`" if r["issue"] == "#1134" else "no per-issue diff")
        state = "open upstream, fix not merged" if r["issue"].startswith("#") else "not filed"
        fix = (f"fixed in `quorum-fixes.patch` hunk `{r['hunk']}`: {r['what']}; "
               f"{per}; {state}")
        out.append(f"| {issue} | `{r['symbol']}` | `src/openminion/{r['rel']}:{r['line']}` | {fix} | `{r['test']}` |")
    out.append("")
    out.append("Generated by `scripts/gen_docs.py` from the hunk headers of `docs/patches/upstream/quorum-fixes.patch`; "
               "`tests/test_w8_anchor_table.py` checks each line holds its symbol in the installed 0.1.26.")
    return "\n".join(out)


def _blocks(f) -> dict[str, dict[str, str]]:
    ranges = sdk_ranges()
    bad = check_ranges(ranges)
    if bad:
        raise SystemExit("SDK cite drift: " + "; ".join(bad) + ". Fix: move the anchor in scripts/gen_docs.py sdk_ranges()")
    out = {"README.md": {"split": block_split(f["main"])[0], "calls": block_calls(f["main"]),
                         "sdk": block_sdk(f["main"], f["gated"], f["write"], f["resume"], ranges)}}
    anchors = block_anchors(anchor_rows())
    for name in ANCHOR_DOCS:
        out.setdefault(name, {})["anchors"] = anchors
    return out


def _fill_block(text: str, name: str, body: str) -> tuple[str, bool]:
    pat = re.compile(rf"(<!-- gen:{name} -->\n).*?(\n<!-- /gen:{name} -->)", re.S)
    if not pat.search(text):
        return text, False
    return pat.sub(lambda mo: mo.group(1) + "\n" + body + "\n" + mo.group(2), text, count=1), True


def render() -> tuple[dict[str, str], list[str]]:
    f = facts()
    out, problems = {}, []
    blocks = _blocks(f)
    optional, subs_by_file = _subs(f)
    for name in list(subs_by_file) + [n for n in blocks if n not in subs_by_file]:
        subs = subs_by_file.get(name, [])
        text = (ROOT / name).read_text()
        for pat, rep in subs:
            text, n = re.subn(pat, lambda _mo, rep=rep: rep, text, flags=re.M)
            if n == 0 and pat not in optional:
                problems.append(f"{name}: no sentence matches /{pat}/. Fix: restore the sentence or drop the pattern")
        for bname, body in blocks.get(name, {}).items():
            text, ok = _fill_block(text, bname, body)
            if not ok:
                problems.append(f"{name}: missing <!-- gen:{bname} --> markers")
        out[name] = text
    html = (ROOT / "docs" / "index.html").read_text()
    data = re.search(r'<script id="quorum-data" type="application/json">(.*?)</script>',
                     (EV / "workbench.html").read_text(), re.S).group(1)
    out["docs/index.html"] = re.sub(r'(<script id="quorum-data" type="application/json">).*?(</script>)',
                                    lambda mo: mo.group(1) + data + mo.group(2), html, count=1, flags=re.S)
    return out, problems


def main(argv: list[str]) -> int:
    out, problems = render()
    drift = []
    for name, text in out.items():
        old = (ROOT / name).read_text()
        if old == text:
            continue
        drift.append(name)
        if "--check" in argv:
            diff = list(difflib.unified_diff(old.splitlines(), text.splitlines(), name, "generated", n=0, lineterm=""))
            print("\n".join(line[:240] for line in diff[:30]))
        else:
            (ROOT / name).write_text(text)
    for p in problems:
        print("PROBLEM", p)
    if "--check" in argv:
        if drift:
            print("DRIFT:", ", ".join(drift), "Fix: python scripts/gen_docs.py")
        return 1 if drift or problems else 0
    print("wrote:", ", ".join(drift) or "nothing (already current)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
