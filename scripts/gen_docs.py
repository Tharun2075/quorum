#!/usr/bin/env python3
"""Fill every number in the docs from the evidence files and the code.

    python scripts/gen_docs.py           # rewrite README, STATUS, BUILDING_BLOCKS_TESTED, the patch docs, docs/index.html, the tworun README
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
# Recorded runs before 2026-12-14 named the local miners with the retired prefix; docs show the current id.
_LEGACY_MINER_ID = ("local-standin-m", "local-m")


def _miner_ids(text: str) -> str:
    return text.replace(*_LEGACY_MINER_ID)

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
                    f"{r.get('priority')} ({r.get('priority_votes')}){', disputed' if r.get('priority_disputed') else ''} | {'yes' if r.get('retried') else 'no'} | "
                    f"`{r.get('approval_decision')}` |")
    return "\n".join(rows)


def gate_sentence(main) -> str:
    """One generated sentence for the per-claim gate of the headline run (README, STATUS, BUILDING_BLOCKS_TESTED)."""
    s = main["summary"]
    return (f"Per-claim gate, headline run (`{main['sid']}`): `{s['gated_rows_written']}` VERIFIED/OVERRIDDEN rows "
            f"written to [gated_verified_digest.md](evidence/gated_verified_digest.md), "
            f"`{s['gated_rows_held']}` split claim(s) held for review in [held_claims.md](evidence/held_claims.md)")


GATE_PAT = (r"Per-claim gate, headline run \(`quorum-[0-9a-f]{10}`\): `\d+` VERIFIED/OVERRIDDEN rows written to "
            r"\[gated_verified_digest\.md\]\(evidence/gated_verified_digest\.md\), `\d+` split claim\(s\) held for "
            r"review in \[held_claims\.md\]\(evidence/held_claims\.md\)")


def issue_source(main) -> str:
    """Where the headline run's issues came from, read from that run's own plan.json (issue_fetch)."""
    meta = json.loads((EV / "sessions" / main["sid"] / "plan.json").read_text())["issue_fetch"]
    where = "live from the GitHub API" if meta["source"] == "github_api" else "from the bundled fixture"
    return (f"issues fetched {where} (`{meta.get('repo')}`, {len(meta.get('issue_numbers') or [])} issues, "
            f"fetched `{meta.get('fetched_at')}`)")


SOURCE_PAT = r"issues fetched (?:live from the GitHub API|from the bundled fixture) \(`[^`]*`, \d+ issues, fetched `[^`]*`\)"


def body_cap() -> int:
    m = re.search(r"^ISSUE_BODY_CAP = (\d+)", (ROOT / "src/quorum/consensus.py").read_text(), re.M)
    if not m:
        raise SystemExit("src/quorum/consensus.py has no ISSUE_BODY_CAP. Fix: update body_cap() in scripts/gen_docs.py")
    return int(m.group(1))


def _split_line(r) -> str:
    kind = "is the injected split" if (r.get("replay_inputs") or {}).get("injected_split") else "split naturally"
    # A claim can clear the score and still be held: the cited issue-ID sets must match (a hard rule).
    sc, th = r['agreement_score'], r['threshold']
    why = (f"score `{sc:.2f} < {th:.2f}`" if sc < th else
           f"score `{sc:.2f} >= {th:.2f}` but the miners cited different issue-ID sets")
    return (f"Call #{r['call_index']} (`{r['claim_id']}`) {kind} ({why}), {'was retried' if r.get('retried') else 'was not retried'}, approval "
            f"`{r.get('approval_decision')}` -> **`{r['status']}`** (`quorum replay evidence/run.jsonl --call {r['call_index']}`)")


def split_sentences(main) -> str:
    """README: one sentence per claim that is not VERIFIED, read from run.jsonl."""
    out = []
    for r in main["recs"]:
        if r["status"] == "VERIFIED":
            continue
        if (r.get("replay_inputs") or {}).get("injected_split"):
            out.append(f"Call {r['call_index']} (`{r['claim_id']}`) is the injected test split (`--inject-split-call {r['call_index']}`).")
        else:
            sc, th = r['agreement_score'], r['threshold']
            why = (f"score `{sc:.2f} < {th:.2f}`; the miners disagreed" if sc < th else
                   f"score `{sc:.2f} >= {th:.2f}` but the miners cited different issue-ID sets")
            out.append(f"Call {r['call_index']} (`{r['claim_id']}`) split on its own ({why}, no injection was needed).")
    return " ".join(out) or "No claim split in this run."


def block_headline(main) -> str:
    groups: dict[tuple, list[int]] = collections.defaultdict(list)
    for r in main["recs"]:
        groups[(r["status"], r.get("priority"), r.get("priority_votes"))].append(r["call_index"])
    prio = "; ".join(f"{st} `{p}` {v} votes: {len(c)} claim(s) (calls {', '.join(map(str, c))})"
                     for (st, p, v), c in sorted(groups.items(), key=lambda kv: (kv[0][0] != "VERIFIED", -len(kv[1]))))
    splits = [r for r in main["recs"] if r["status"] != "VERIFIED"]
    return "\n".join([
        f"- **Full {main['n']}-Claim Multi-Model Digest (`{main['sid']}`, 3 distinct local open models as miners, {main['date']}; "
        f"{issue_source(main)}):**",
        f"  - Completed `{main['n']}/{main['n']}` claims: `{main['V']}` VERIFIED, `{main['U']}` UNVERIFIED, "
        f"`{main['F']}` FALLBACK, `{main['T']}` TIMEOUT.",
        f"  - Priorities: {prio}. `priority` and `next_action` (weight 0.15) are voted fields in the miner Decision.",
        *(f"  - {_split_line(r)}." for r in splits),
        f"  - {gate_sentence(main)}. Issue-derived **Maintainer Triage Matrix** in [evidence/digest.md](evidence/digest.md): "
        "a VERIFIED cluster is `TRIAGED` even when one issue inside it split.",
    ])


_NUM = {1: 'one', 2: 'two', 3: 'three', 4: 'four'}


def block_sdk(main, write, resume, ranges) -> str:
    two = _run(EV / "live-local-tworun" / "run2")
    evs = two["sdk"]["events"]
    # Tworun facts come from the run files: models from run2's miner records, events from both runs' sdk_events.json.
    n_models = len({m["model"] for r in two["recs"] for m in r["miners"]})
    run1_evs = json.loads((EV / "live-local-tworun" / "run1" / "sdk_events.json").read_text())["events"]
    run1_saved = any(e.get("event") == "memory.saved" for e in run1_evs)
    probes = [next(e for e in x if e.get("event") == "diagnostics.probe") for x in (run1_evs, evs)]
    probe_both = len({(e["id"], e["status"]) for e in probes}) == 1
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
    ev = f"[evidence/sdk_events.json](evidence/sdk_events.json)"
    rows = [
        f"| OpenMinion 0.1 Building Block | How It Drives the Digest Workflow | Exact Call-Site `file:line` & Evidence | Live event ({ev}, session `{main['sid']}`) |",
        "|---|---|---|---|",
        f"| `APIRuntime` & `runtime_posture` | Boots SQLite, `PolicyCtl`, and {s['tool_inventory_count']}-tool inventory (`runtime_mode: \"{mode}\"`) | {_cite(ranges['apiruntime'])} · {ev} | `apiruntime.booted` at {boot_ts} (no run id on this event) |",
        f"| `subagent` & `Handoff` execution | Executes `worker_subagent.run()` inside isolated `SubagentRunContext` to produce typed `IssueClusterSummary` embedded in `digest.md` | {_cite(ranges['handoff'])} · [evidence/digest.md](evidence/digest.md) | `{main['events']['handoff.dispatched']}` `handoff.dispatched` (parent + child run ids), `{main['events']['handoff.parent_direct']}` `handoff.parent_direct` |",
        f"| `ToolRegistry.execute_calls` (`READ_ONLY`) | Drives `fetch_openminion_issues` + all {main['n']} `quorum_consensus_call` calls (`tools_executed_count: {s['tools_executed_count']}` = every tool call plus the approved digest write) through OpenMinion's `ToolRegistry` | {_cite(ranges['tools'])} | `tool.executed` ({main['events']['tool.executed']} events) |",
        f"| `PolicyCtl` approval gate, per claim (`WRITE_SAFE + dangerous`) | Checks `write_issue_digest`; the gated file gets only VERIFIED rows (OVERRIDDEN rows marked as operator overrides); split claims are held in `held_claims.md`, never dropped and never shown as settled; with no writable row the write is refused | {_cite(ranges['policy'])} | {gate_sentence(main)}; event `claims.held_for_review` ({main['events']['claims.held_for_review']}) |",
        f"| `PolicyCtl` approval gate, allowed | Same check with {write['V']}/{write['n']} VERIFIED claims: `REQUIRE_CONFIRM` becomes `ALLOW` and the gated file is written | same call sites | [evidence/live-local-gated-write/](evidence/live-local-gated-write/): event `tool.approval_allowed_and_written`, grant `{grant[:8]}…`, [gated_verified_digest.md](evidence/live-local-gated-write/gated_verified_digest.md), `gated_write_permitted: {str(write['summary']['gated_write_permitted']).lower()}` |",
        f"| Durable Sessions & `quorum resume` | Restores `APIRuntime`, `plan.json`, `run.jsonl`, and `MemoryBundle`, then finishes claims `k+1..N` via `ToolRegistry.execute_calls` without duplication | {_cite(ranges['resume'])} | **Live:** [evidence/live-local-resume/](evidence/live-local-resume/), session `{resume['sid']}`, paused after 5 claims then `quorum resume --sdk-turn`: `session_resumed: {str(resume['summary']['session_resumed']).lower()}`, {resume['n']} claims, `{resume['dupes']}` duplicate `claim_id`s |",
        f"| `MemoryBundle` (`load_bundle`, `export_bundle`, `save_bundle`, `import_bundle`) | Persists weekly digest counts across sessions and recalls prior run metadata (`import_bundle` only reports the item count, see #1132; the data is read with `load_bundle`) | {_cite(ranges['memory'])} | **Local run** ({_NUM.get(n_models, n_models)} distinct local open models, not the live router): [evidence/live-local-tworun/](evidence/live-local-tworun/), run 1 {'`memory.saved`' if run1_saved else 'no `memory.saved`'}, run 2 session `{two['sid']}` `memory.loaded` (run 1's {mem_loaded['prior_claim_statuses']} claim statuses) then `memory.saved`; its {n_over} split claims replayed with `allow_once` are `OVERRIDDEN`, and its digest lists {changed} cluster(s) whose status changed |",
        f"| Diagnostics & Error Contracts (`ProviderError`, `TurnTimeoutError`, `doctor --check-turn --json`) | Bounds router outages (`FALLBACK`) and turn timeouts (`TIMEOUT`), backed by committed `openminion doctor` output (`27` checks) | {_cite(ranges['diag'])} · [evidence/doctor_check_turn.json](evidence/doctor_check_turn.json) | **Local run:** `diagnostics.probe` `{probe['id']}` = `{probe['status']}` in {'both runs' if probe_both else 'run 2'} of [evidence/live-local-tworun/](evidence/live-local-tworun/); doctor output: [evidence/doctor_check_turn.json](evidence/doctor_check_turn.json) |",
    ]
    return "\n".join(rows)


def block_split(main) -> str:
    # The hero is the injected split call, the same call the workbench screenshots and the film show.
    split = sorted((r for r in main["recs"] if r["status"] == "UNVERIFIED"),
                   key=lambda r: (not (r.get("replay_inputs") or {}).get("injected_split"), r["call_index"]))[0]
    groups: dict[str, list[str]] = collections.defaultdict(list)
    for m in split.get("miners") or []:
        groups[_label(m.get("output"))].append(f"`{m.get('model')}`")
    parts = [f"{' and '.join(ms)} label{'s' if len(ms) == 1 else ''} the claim `{lab}`" for lab, ms in
             sorted(groups.items(), key=lambda kv: -len(kv[1]))]
    return "\n".join([
        "| Step | What happened | Evidence |",
        "|---|---|---|",
        f"| 1. Ask 3 miners | {'; '.join(parts)} | `run.jsonl` call {split['call_index']} `miners` |",
        f"| 2. Split | `{_miner_ids(split.get('disagreement_reason') or '')}` | `disagreement_reason` |",
        f"| 3. Retry once | asked all 3 miners again; still below threshold | `retried: {str(bool(split.get('retried'))).lower()}`, `retry_miners` |",
        f"| 4. Deny | OpenMinion PolicyCtl says `REQUIRE_CONFIRM`; operator answer `{split.get('approval_decision')}`; this claim is held in [held_claims.md](evidence/held_claims.md) and kept out of `gated_verified_digest.md`, while the VERIFIED rows are still written there | `approval_decision: {split.get('approval_decision')}`, `approval_id: {split.get('approval_id')}` |",
        f"| 5. UNVERIFIED | claim listed in `digest.md` stamped `UNVERIFIED` with all 3 miner outputs attached; never shown as settled | `status: {split['status']}`, [evidence/digest.md](evidence/digest.md) |",
    ]), split


# ---------------------------------------------------------------- render

def _events(folder: Path) -> list[dict]:
    return json.loads((folder / "sdk_events.json").read_text())["events"]


def _first(events: list[dict], name: str) -> dict:
    return next(e for e in events if e.get("event", e.get("type")) == name)


def _tworun() -> dict:
    """Facts for the two-run memory test, read from run1 (digest.md, sdk_events.json) and run2 (full output)."""
    r1, r2 = EV / "live-local-tworun" / "run1", EV / "live-local-tworun" / "run2"
    d1, d2 = (r1 / "digest.md").read_text(), (r2 / "digest.md").read_text()
    dj2 = json.loads((r2 / "digest.json").read_text())
    ev1, ev2 = _events(r1), _events(r2)
    counts = re.search(r"\*\*Counts:\*\* `(\d+)` claims \| `(\d+)` VERIFIED \| `(\d+)` UNVERIFIED", d1)
    changed = re.search(r"\*\*Changed since last run \(`(%s)`\):\*\* (.*)$" % SID, d2, re.M)
    models = list(dict.fromkeys(re.findall(r"-> `([^`]+)`", d2.split("\n\n")[0] + "\n" + next(
        (ln for ln in d2.splitlines() if "Miner Roster" in ln), ""))))
    plan = json.loads(next((r2 / "sessions" / dj2["session_id"]).glob("plan.json")).read_text())

    def fail(events):
        e = next((x for x in events if str(x.get("event", "")).startswith("claim_summary.retry_after_")), None)
        kind = "provider error" if e and e["event"].endswith("provider_error") else "output-validation error"
        code = re.search(r"ProviderError: (\w+)", e["reason"]) if e else None
        return kind + (f" (`{code.group(1)}`)" if code else "")

    return {
        "date": re.search(r"\*\*Generated:\*\* `(%s)" % DATE, d1).group(1),
        "sid1": re.search(r"\*\*Session ID:\*\* `(%s)`" % SID, d1).group(1), "sid2": dj2["session_id"],
        "n1": int(counts.group(1)), "v1": int(counts.group(2)), "u1": int(counts.group(3)),
        "held1": len(_first(ev1, "claims.held_for_review")["claims"]),
        "models": models, "source": plan["issue_source"],
        "loaded": _first(ev2, "memory.loaded"), "saved1": _first(ev1, "memory.saved"),
        "overridden": [c["claim_id"] for c in dj2["claims"] if c["status"] == "OVERRIDDEN"],
        "v2": dj2["verified_count"], "n2": dj2["total_claims"],
        "changed_ids": changed.group(2).count("->") if changed else 0,
        "changed_sid": changed.group(1) if changed else "", "fail1": fail(ev1), "fail2": fail(ev2),
        "probe": all(_first(ev, "diagnostics.probe").get("status") == "ok" for ev in (ev1, ev2)),
    }


def tworun_readme(t: dict) -> str:
    ov = ", ".join(f"`{c}`" for c in t["overridden"])
    return f"""# Two back-to-back local runs ({t['date']})

Local run on our own machine with three different local open models (`--backend local`), not the live Cortensor router.
Issues come from the live read-only GitHub API (`source: {t['source']}` in each session's plan).
Each miner slot is its own server and model: {", ".join(f"`{m}`" for m in t['models'])}.
Before each run the harness checked three distinct served models, a real load time on each, and that no call had identical outputs in all three slots.

Run 1 (`{t['sid1']}`) starts with no memory bundle and answers the per-claim gate with `deny`:
`gated_verified_digest.md` gets the {t['v1']} VERIFIED claims, and the {t['held1']} split claim(s) go to `held_claims.md` (`claims.held_for_review`), never shown as VERIFIED. It saves a bundle (`memory.saved`, {t['saved1']['claim_statuses']} claim statuses).
Run 2 (`{t['sid2']}`) loads it (`memory.loaded`, prior session `{t['loaded']['prior_session']}`) and answers with `allow_once`.
Its {t['n2']} rows are all written; its {len(t['overridden'])} split claim(s) ({ov}) are stamped
`OVERRIDDEN: operator allow_once, not consensus-verified`, never `VERIFIED`.
Its digest.md lists the claims whose status changed since run 1 ("Changed since last run", {t['changed_ids']} cluster(s)).
In run 1 the claim-summary step failed on an {t['fail1']} and the gate ran directly (`claim_summary.direct_gate_after_summary_failure`); in run 2 the first summary try failed on a {t['fail2']}, then the same direct gate ran.
`diagnostics.probe` reports `ok` in {"both runs" if t['probe'] else "NOT ALL runs"}.
Run 1 keeps its sdk_events.json, digest.md and the two gate files; run 2 keeps the full output.
The only edit after the runs: the absolute output path was rewritten to the repo-relative path. Model text is untouched.

Generated by `scripts/gen_docs.py` from the files in `run1/` and `run2/`; `--check` fails if this file drifts from them.
"""


def facts() -> dict:
    main = _run(EV)
    return {"main": main, "write": _run(EV / "live-local-gated-write"),
            "resume": _run(EV / "live-local-resume"), "tests": _tests(), "tworun": _tworun(),
            "clean": _clean_clone()}


def _clean_clone() -> dict:
    text = (EV / "clean-clone-timing.txt").read_text()
    pick = lambda pat: re.search(pat, text, re.M).group(1)  # noqa: E731
    return {"date": pick(r"^# .*\((%s)\)" % DATE), "python": pick(r"^python_selected: Python (\S+)"),
            "wall": pick(r"^wall_time: ([\d.]+)s"), "exit": pick(r"^exit_code: (\d+)"), "passed": pick(r"(\d+) passed")}


def _subs(f) -> dict[str, list[tuple[str, str]]]:
    m, w, r, t, cc = f["main"], f["write"], f["resume"], f["tests"], f["clean"]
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
        (GATE_PAT, gate_sentence(m)),
        (SOURCE_PAT, issue_source(m)),
    ]
    optional = {pat for pat, _ in common}
    return optional, {
        "README.md": common + [
            (rf"recorded local run `{SID}` on {DATE}", f"recorded local run `{m['sid']}` on {m['date']}"),
            (r"\d+ claims, (?=`\d+` VERIFIED, `\d+` UNVERIFIED, `\d+` FALLBACK)", f"{m['n']} claims, "),
            (r"(?<=` TIMEOUT\. )(?:Call \d+ \(`|No claim split).*$", split_sentences(m)),
            (r"^## Call \d+: split", f"## Call {split['call_index']}: split"),
            (rf"Per-call table for the local run \(`{SID}`\)", f"Per-call table for the local run (`{m['sid']}`)"),
            (r"Issue bodies truncated \(`\d+` chars\)", f"Issue bodies truncated (`{body_cap()}` chars)"),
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
            (r"^Last verified: `[^`]+`(?: \(date of the last `\./scripts/verify\.sh`, from `evidence/verify_run\.txt`\))?", f"Last verified: `{t['date']}` (date of the last `./scripts/verify.sh`, from `evidence/verify_run.txt`)"),
            (rf"headline local run `{SID}`", f"headline local run `{m['sid']}`"),
            (rf"`handoff\.dispatched` in run `{SID}`", f"`handoff.dispatched` in run `{m['sid']}`"),
            (rf"`handoff\.dispatched` in `{SID}`", f"`handoff.dispatched` in `{m['sid']}`"),
            (r"^- \*\*Clean-Clone README Test.*\n  - .*$",
             f"- **Clean-Clone README Test (`./scripts/verify.sh` on a fresh clone, {cc['date']}):**\n"
             f"  - Python {cc['python']}, {cc['passed']} tests (the suite on that date) all passed, exit `{cc['exit']}`, wall time `{cc['wall']}s` "
             "([evidence/clean-clone-timing.txt](evidence/clean-clone-timing.txt)); offline router/local path, "
             "`--backend portal` not timed on a clean clone."),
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
# (issue, file under src/openminion/, symbol that must sit on the anchor line, test that pins the bug, what the fix does,
#  token that must appear in the patch's added lines for that file, so the fix text cannot drift from the diff)
ANCHOR_SPEC = [
    ("#1131", "tools/decorator.py", "def tool(", f"{_UT}::test_issue_1131_tool_decorator_on_instance_method_never_binds_self", "binds `self` for methods", "_ToolMethod"),
    ("#1131", "tools/decorator.py", "def _wrap(", f"{_UT}::test_issue_1131_tool_decorator_on_instance_method_never_binds_self", "binds `self` for methods", "_ToolMethod"),
    ("#1132", "modules/memory/portability/bundle.py", 'trust_mode: str = "direct",', f"{_UT}::test_issue_1132_import_bundle_reports_items_but_stores_nothing", "docstring only: says it never applies and points to `MemoryService.import_bundle_snapshot`", "import_bundle_snapshot"),
    ("#1133", "base/config/providers.py", "session_id: int = 1", f"{_SF}::test_finding_cortensor_default_session_id_1_false_passes_probe", "default `session_id` stays 1; records whether it was set explicitly", "session_id_explicit"),
    ("#1133", "services/health/probes.py", "def _resolve_cortensor_session_candidates(", f"{_SF}::test_finding_cortensor_default_session_id_1_false_passes_probe", "probe reports a defaulted session as not configured", "session_id_explicit"),
    ("#1134", "api/core/bootstrap.py", "class RuntimeBootstrapMixin", f"{_SF}::test_finding_api_runtime_lacks_context_manager_protocol", "adds `__enter__`/`__exit__` to the bootstrap mixin", "def __enter__"),
    ("#1137", "modules/tool/runtime/registry_toolspec.py", "def _tool_result_from_payload(", f"{_UT}::test_issue_1137b_failed_tool_execution_result_reported_as_ok", "(B) rejects a handler's `ToolExecutionResult` return", "TOOL_HANDLER_RETURN_UNSUPPORTED"),
    ("#1137", "modules/tool/runtime/registry_toolspec.py", "enforce_watch_target_binding(", f"{_UT}::test_issue_1137a_watch_target_mismatch_raises_out_of_execute_calls", "(A) binding mismatch returns the existing denial before effects", "enforce_watch_target_binding(validated_args"),
    ("#1138a", "modules/memory/portability/merger.py", '"normalized_key_conflict"', f"{_UT}::test_issue_1138a_supersede_import_leaves_both_versions_active", "(A) supersede only on an exact-id conflict; error/skip/dry-run unchanged", "exact_id_conflict"),
    ("#1138a", "modules/memory/portability/merger.py", "supersede_by_contradiction(", f"{_UT}::test_issue_1138a_supersede_import_leaves_both_versions_active", "(A) supersede only on an exact-id conflict; error/skip/dry-run unchanged", "exact_id_conflict"),
    ("#1138b", "modules/memory/portability/service.py", "if not include_candidates:", f"{_UT}::test_issue_1138b_full_export_empty_scopes_drops_candidates", "(B) `scopes=[]` lists candidates through the existing `candidate_list`", "candidate_list"),
    ("#1150", "modules/tool/runtime/registry_toolspec.py", "return handler(runtime_ctx, arguments)", f"{_UT}::test_issue_1150_ambiguous_handler_that_raises_is_invoked_twice", "calls an unresolved-order handler once as `handler(arguments, runtime_ctx)`; no swapped retry", "return handler(arguments, runtime_ctx)"),
    ("#1151", "api/handoff.py", "+ timedelta(seconds=template.timeout_seconds or 900)", f"{_UT}::test_issue_1151_delegated_memory_grant_outlives_the_absolute_deadline", "caps the delegated-memory grant expiry at the absolute deadline (grant only; recomputing the per-run timeout and rejecting post-deadline runs is a follow-up beyond the posted proposal)", "min(expires, deadline)"),
    ("#1152", "modules/brain/runtime/context.py", '"applied_turn_steering",', f"{_UT}::test_issue_1152_judge_phase_hint_filter_drops_available_memory_refs", "adds `available_memory_refs` to the judge phase hint allowlist", '"available_memory_refs",'),
    ("F2", "modules/llm/providers/cortensor/adapter.py", 'return f"{normalized}/chat/completions"', f"{_SF}::test_finding_cortensor_openai_chat_url_retains_api_v2_prefix", "drops the `/api/v2` prefix", "/api/v2"),
    ("F3", "services/runtime/ingress/types.py", "def stream(", f"{_SF}::test_finding_runtime_turn_handle_stream_ignores_default_timeout_s", "passes the default `timeout_s`", "effective_timeout"),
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


def patch_added(patch: Path = PATCH) -> dict[str, str]:
    """{path under src/openminion/: every added (+) line of that file joined}."""
    added: dict[str, list[str]] = collections.defaultdict(list)
    rel = None
    for line in patch.read_text().splitlines():
        if m := re.match(r"diff --git a/src/openminion/(\S+) b/", line):
            rel = m.group(1)
        elif rel and line.startswith("+") and not line.startswith("+++"):
            added[rel].append(line[1:])
    return {k: "\n".join(v) for k, v in added.items()}


def anchor_rows(patch: Path = PATCH) -> list[dict]:
    """Each issue's file:line in the ORIGINAL 0.1.26 file: the old-side line inside a patch hunk holding the symbol."""
    hunks, added, rows = patch_hunks(patch), patch_added(patch), []
    for issue, rel, symbol, test, what, token in ANCHOR_SPEC:
        if token and token not in added.get(rel, ""):
            raise SystemExit(f"anchor {issue}: fix text says `{what}` but `{token}` is in no added line of {rel} "
                             f"in {patch.name}. Fix: update the fix text and token in ANCHOR_SPEC")
        hit = [(start, i) for start, old in hunks.get(rel, []) for i, text in enumerate(old) if symbol in text]
        if not hit:
            raise SystemExit(f"anchor {issue} `{symbol}` is in no hunk of {rel} in {patch.name}. "
                             "Fix: update ANCHOR_SPEC in scripts/gen_docs.py to a symbol inside the hunk")
        start, i = hit[0]
        hunk = next(f"-{s},{len(o)}" for s, o in hunks[rel] if s == start)
        rows.append({"issue": issue, "rel": rel, "symbol": symbol, "line": start + i, "hunk": hunk,
                     "test": test, "what": what})
    return rows


UPSTREAM_ROWS = [
    ('1131-refuse', '[issue-1131-refuse.diff](issue-1131-refuse.diff)', '[#1131](https://github.com/openminion/openminion/issues/1131) `@tool` on an instance method never binds `self`: option 1, refuse', '`decorator.py`: `@tool` on a function whose first parameter is an unbound `self`/`cls` raises a clear `TypeError` naming the function and the supported forms, at decoration and at agent registration, before any tool is built; module functions, `@staticmethod` and the #500/#501 paths are unchanged', '`tests/tools/test_decorator.py`: 2 new tests fail on dev; 36 passed with this diff alone on dev 8744a8a; full CI in `make-ci-check.log`'),
    ('1131-bind', '[issue-1131-bind.diff](issue-1131-bind.diff)', '[#1131](https://github.com/openminion/openminion/issues/1131) option 2, explicit binding', '`decorator.py`: the same refusal, plus `tool(instance.method)` on an explicitly bound method builds a per-instance tool without `self` in its arguments (sync, async and classmethods, positional-only parameters, `__slots__` instances, no reflection cache); the class attribute is not changed', '`tests/tools/test_decorator.py`: 4 new tests fail on dev; 38 passed with this diff alone on dev 8744a8a; full CI in `make-ci-check.log`'),
    ('1132', '[issue-1132.diff](issue-1132.diff)', '[#1132](https://github.com/openminion/openminion/issues/1132) `import_bundle()` stores nothing', '`bundle.py`: docstring only: says the helper plans and never applies, and points to the existing `MemoryService.import_bundle_snapshot` path; result shape and accepted versions unchanged (version readers stay with #1038); 1 docstring test', '`tests/memory/test_public_portability.py`: 8 passed with this diff alone on dev 8744a8a; full CI in `make-ci-check.log`'),
    ('1133', '[issue-1133.diff](issue-1133.diff)', '[#1133](https://github.com/openminion/openminion/issues/1133) default `session_id=1` passes the doctor probe', '`probes.py`: the default stays 1; when the only resolved session is the built-in default the probe warns that it is the default and that the check does not verify reachability, instead of reporting it configured; no new config field; `docs/getting-started.md` documents the default', '`tests/test_doctor_command.py`: 1 new test fails on dev; 26 passed with this diff alone on dev 8744a8a; full CI in `make-ci-check.log`'),
    ('1134', '[issue-1134.diff](issue-1134.diff)', '[#1134](https://github.com/openminion/openminion/issues/1134) `APIRuntime` has no `with`', '`api/runtime.py`: additive `__enter__`/`__exit__` that call the existing `close()`, same as `try`/`finally`: body exceptions propagate, cleanup failures are not suppressed, repeated close stays a no-op, a shared runtime stays open until its own exit', '`tests/test_api_runtime.py`: 4 new tests fail on dev; 38 passed with this diff alone on dev 8744a8a; full CI in `make-ci-check.log`'),
    ('1137a', '[issue-1137a.diff](issue-1137a.diff)', '[#1137](https://github.com/openminion/openminion/issues/1137) part A: watch-target mismatch raises out of `execute_calls`', '`registry_toolspec.py`: the binding check still runs before any effect; a mismatch becomes the existing `POLICY_DENIED` result for that call (same code, details, call id) through the existing result owner; no new catch-all or retry', '`tests/modules/tool/test_registry_toolspec_runtime.py`: 1 new test fails on dev; 19 passed with this diff alone on dev 8744a8a; full CI in `make-ci-check.log`'),
    ('1137b', '[issue-1137b.diff](issue-1137b.diff)', '[#1137](https://github.com/openminion/openminion/issues/1137) part B: `ToolExecutionResult` return nested as success', '`registry_toolspec.py`: the reject option: a handler return that is not the declared mapping gets `TOOL_HANDLER_RETURN_UNSUPPORTED`; mapping success/error results unchanged; #887 serialization not touched', '`tests/modules/tool/test_registry_toolspec_runtime.py`: 1 new test fails on dev; 19 passed with this diff alone on dev 8744a8a; full CI in `make-ci-check.log`'),
    ('1138a', '[issue-1138a.diff](issue-1138a.diff)', '[#1138](https://github.com/openminion/openminion/issues/1138) part A: supersede import leaves both versions active', '`merger.py`: supersede only when the record is an exact-id conflict in preserve mode; identical re-import, `error`/`skip`/`dry_run` and normalized-key conflicts unchanged; the merge branch moves into `_direct_conflict` / `_store_direct_record` so `_import_direct_mode` is 155 LOC (baseline lowered, never raised)', '`tests/memory/test_memory_export_import.py`: 8 passed with this diff alone on dev 8744a8a; full CI in `make-ci-check.log`'),
    ('1138b', '[issue-1138b.diff](issue-1138b.diff)', '[#1138](https://github.com/openminion/openminion/issues/1138) part B: empty-scope export drops candidates', '`service.py`: `scopes=[]` with `include_candidates=True` lists candidates through the existing `candidate_list` API with no scope filter; scoped exports and `include_candidates=False` unchanged; no backend change', '`tests/memory/test_memory_export_import.py`: 6 passed with this diff alone on dev 8744a8a; full CI in `make-ci-check.log`'),
    ('1150', '[issue-1150.diff](issue-1150.diff)', '[#1150](https://github.com/openminion/openminion/issues/1150) unresolved-order tool handler that raises is invoked twice', '`registry_toolspec.py`: a handler whose first two parameter names do not settle the order is called once as `handler(arguments, runtime_ctx)`; no swapped retry; name-resolved handlers unchanged; one CHANGELOG line', 'dev 8744a8a: `tests/modules/tool` 244 passed, 1 failed (`test_dependency_readiness::test_inventory_probes_only_when_readiness_is_requested`, which also fails on clean dev 8744a8a)'),
    ('1151', '[issue-1151.diff](issue-1151.diff)', '[#1151](https://github.com/openminion/openminion/issues/1151) delegated-memory grant outlives the absolute deadline', '`handoff.py`, `agent.py`: grant-expiry only prototype: the grant `expires_at` is `min(now + timeout, deadline)`; recomputing the remaining per-run timeout and rejecting runs after the deadline (the payload timeout frozen at `subagent()` time) is a follow-up beyond the posted proposal, not in this diff; no CHANGELOG line', 'dev 8744a8a: `tests/api/test_handoff.py` 38 passed; grant-expiry control from the issue thread (+0.8 s past the deadline on dev, at the deadline with the diff); `tests/issue_1151_cases.py` flips on 0.1.26 vs the bundle (2 grant cases fail, pass patched; a scope-control case passes in both)'),
    ('1152', '[issue-1152.diff](issue-1152.diff)', '[#1152](https://github.com/openminion/openminion/issues/1152) judge phase drops `available_memory_refs`', '`context.py`: adds `available_memory_refs` to the judge phase hint allowlist; the `_llm_call_id` contract question is not part of the diff; one CHANGELOG line', 'dev 8744a8a: `tests/brain` 4630 passed, 1 skipped'),
]


def block_upstream() -> str:
    """Per-issue diff table with the maintainer-acceptable column from docs/patches/upstream/acceptability.json."""
    acc = {a["issue"]: a for a in json.loads((PATCH.parent / "acceptability.json").read_text())}
    out = ["| Diff | Issue | What it changes | Test result | Ready to apply as is (our view, not maintainer approval) |", "|---|---|---|---|---|"]
    for n, diff, issue, what, result in UPSTREAM_ROWS:
        a = acc.get(f"diff:{n}") or acc[f"#{n}"]
        out.append(f"| {diff} | {issue} | {what} | {result} | {a['acceptable_as_is']}: {a['why']} |")
    out += ["", "Generated by `scripts/gen_docs.py` from `UPSTREAM_ROWS` and `docs/patches/upstream/acceptability.json`."]
    return "\n".join(out)


def block_anchors(rows) -> str:
    acc_file = PATCH.parent / "acceptability.json"
    acc = {a["issue"]: a for a in json.loads(acc_file.read_text())} if acc_file.exists() else {}
    out = ["| Issue | Symbol | `file:line` in openminion 0.1.26 | Fix status | Ready to apply as is (our view, not maintainer approval) | Test that pins the bug |",
           "|---|---|---|---|---|---|"]
    for r in rows:
        n = r["issue"].lstrip("#")
        num, part = re.sub(r"\D", "", n), re.sub(r"\d", "", n)
        label = f"#{num}" + (f" part {part.upper()}" if part else "")
        issue = _FINDING.get(r["issue"]) or f"[{label}]({_ISSUE}{num})"
        per = (", ".join(f"`{p.name}`" for p in sorted(PATCH.parent.glob(f"issue-{n}*.diff")))
               or "no per-issue diff")
        state = "open upstream, proposal only (not merged, not approved)" if r["issue"].startswith("#") else "not filed"
        fix = (f"local patch proposal in `quorum-fixes.patch` hunk `{r['hunk']}`: {r['what']}; "
               f"{per}; {state}")
        a = acc.get(r["issue"])
        ok = f"{a['acceptable_as_is']}: {a['why']}" if a else "n/a (not filed upstream)"
        out.append(f"| {issue} | `{r['symbol']}` | `src/openminion/{r['rel']}:{r['line']}` | {fix} | {ok} | `{r['test']}` |")
    out.append("")
    out.append("Generated by `scripts/gen_docs.py` from the hunk headers of `docs/patches/upstream/quorum-fixes.patch` "
               "(each fix text is checked against a token in the patch's added lines) and "
               "`docs/patches/upstream/acceptability.json` (our reading of each maintainer comment); "
               "`tests/test_w8_anchor_table.py` checks each line holds its symbol in the installed 0.1.26.")
    return "\n".join(out)


def _blocks(f) -> dict[str, dict[str, str]]:
    ranges = sdk_ranges()
    bad = check_ranges(ranges)
    if bad:
        raise SystemExit("SDK cite drift: " + "; ".join(bad) + ". Fix: move the anchor in scripts/gen_docs.py sdk_ranges()")
    out = {"README.md": {"split": block_split(f["main"])[0], "calls": block_calls(f["main"]),
                         "sdk": block_sdk(f["main"], f["write"], f["resume"], ranges)},
           "STATUS.md": {"headline": block_headline(f["main"])}}
    anchors = block_anchors(anchor_rows())
    for name in ANCHOR_DOCS:
        out.setdefault(name, {})["anchors"] = anchors
    out["docs/patches/upstream/README.md"]["upstream"] = block_upstream()
    return out


def _fill_block(text: str, name: str, body: str) -> tuple[str, bool]:
    pat = re.compile(rf"<!-- gen:{name} -->.*?<!-- /gen:{name} -->", re.S)
    if not pat.search(text):
        return text, False
    filled = f"<!-- gen:{name} -->\n\n{body}\n\n<!-- /gen:{name} -->"
    return pat.sub(lambda _mo: filled, text, count=1), True


def index_header(html: str, m: dict) -> tuple[str, list[str]]:
    """Subtitle session id and the five metric tiles of docs/index.html, from the headline run."""
    problems = []
    html, n = re.subn(rf'(OpenMinion 0\.1\.26 agent · Session <span class="mono">){SID}(</span>)',
                      lambda mo: mo.group(1) + m["sid"] + mo.group(2), html, count=1)
    if n == 0:
        problems.append("docs/index.html: no subtitle with the session id. Fix: restore the 'Session <span class=\"mono\">' line")
    for label, key in (("Claims Processed", "n"), ("Verified", "V"), ("Unverified \\(Split\\)", "U"),
                       ("Fallback", "F"), ("Timeout", "T")):
        html, n = re.subn(rf'(<div class="metric-label">{label}</div>\s*<div class="metric-val"[^>]*>)\d+(</div>)',
                          lambda mo, key=key: mo.group(1) + str(m[key]) + mo.group(2), html, count=1)
        if n == 0:
            problems.append(f"docs/index.html: no metric tile '{label}'. Fix: restore the tile")
    return html, problems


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
    data = _miner_ids(re.search(r'<script id="quorum-data" type="application/json">(.*?)</script>',
                                (EV / "workbench.html").read_text(), re.S).group(1))
    html = re.sub(r'(<script id="quorum-data" type="application/json">).*?(</script>)',
                  lambda mo: mo.group(1) + data + mo.group(2), html, count=1, flags=re.S)
    out["docs/index.html"], bad = index_header(html, f["main"])
    problems += bad
    out["evidence/live-local-tworun/README.md"] = tworun_readme(f["tworun"])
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
