"""Quorum agent orchestrator built on OpenMinion 0.1.26 primitives."""

from __future__ import annotations

import json
import os
import re
import uuid
from contextlib import ExitStack
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Literal

from openminion import (
    APIRuntime,
    Agent,
    AgentOutputValidationError,
    Handoff,
    MemoryBundle,
    ProviderError,
    TurnTimeoutError,
    subagent,
)
from openminion.modules.memory.portability import (
    export_bundle,
    import_bundle,
    load_bundle,
    save_bundle,
)
from openminion.services.health.probes import probe_runtime_bootstrap
from openminion.modules.tool.base import ToolExecutionContext
from openminion.modules.tool.contracts.provider_types import ProviderToolCall

from quorum.consensus import (
    action_rejection_reason,
    evidence_names,
    grounded_in,
    is_specific_action,
    issue_body_text,
)
from quorum.cortensor_adapter import (
    AdapterConfig,
    CortensorConsensusClient,
    replay_consensus_record,
)
from quorum.github_issues import GitHubIssue, cluster_issues, fetch_issues, fetch_issues_with_meta, issues_from_raw
from quorum.models import (
    ConsensusResult,
    DigestClaim,
    IssueClusterSummary,
    IssueDigestReport,
)
from quorum.tools import build_quorum_tools
from quorum.workbench import render_workbench_html

ApprovalMode = Literal["interactive", "allow_once", "deny"]


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _resolve_config_path(config_path: Path | None) -> Path:
    if config_path is not None:
        return config_path
    default_cfg = Path(".openminion") / "agents.json"
    if default_cfg.exists():
        return default_cfg
    pkg_root = Path(__file__).resolve().parents[2]
    return pkg_root / ".openminion" / "agents.json"


def _build_portable_runtime_config(
    *,
    base_config_path: Path,
    adapter_config: AdapterConfig,
    runtime_dir: Path,
) -> Path:
    """Create a session-scoped portable agents.json avoiding hardcoded foreign paths."""
    runtime_dir.mkdir(parents=True, exist_ok=True)
    raw: dict[str, Any] = {}
    if base_config_path.exists():
        raw = json.loads(base_config_path.read_text(encoding="utf-8"))
    raw.setdefault("default_agent", "quorum")
    raw.setdefault("enabled_channels", ["console"])
    raw.setdefault("enabled_plugins", ["validate"])
    raw["storage"] = {"path": str((runtime_dir / "quorum_state.db").resolve())}
    providers = raw.setdefault("providers", {})
    openai_cfg = providers.setdefault("openai", {})
    openai_cfg["base_url"] = adapter_config.local_base_url
    effective_model = adapter_config.local_model
    if effective_model == "auto":
        effective_model = CortensorConsensusClient(adapter_config).resolve_local_miners()[0]["model"]
    openai_cfg["model"] = effective_model
    openai_cfg["api_key_env"] = "QUORUM_LOCAL_API_KEY"
    openai_cfg["timeout_seconds"] = max(45, int(adapter_config.timeout_s))
    # OpenMinion's strategy value "fallback" (its name, not ours) = parse tool calls from text; set QUORUM_TOOL_CALL_STRATEGY=native|hybrid for a
    # local model whose server returns OpenAI tool_calls (e.g. Qwen3 on mlx_lm.server).
    tool_strategy = os.environ.get("QUORUM_TOOL_CALL_STRATEGY", "").strip().lower() or "fallback"
    openai_cfg["tool_call_strategy"] = tool_strategy
    # mlx_lm.server stops every reply at 512 tokens unless the request asks for more; a cut-off tool call
    # comes back unparsable and OpenMinion reports EMPTY_PROVIDER_RESPONSE.
    openai_cfg["max_tokens"] = int(os.environ.get("QUORUM_LOCAL_MAX_TOKENS", "") or 2048)

    agents = raw.setdefault("agents", {})
    quorum_agent = agents.setdefault("quorum", {})
    quorum_agent["provider"] = "openai"
    quorum_agent["model"] = effective_model
    quorum_agent["default_channel"] = "console"
    quorum_agent["provider_config_overrides"] = {
        "base_url": adapter_config.local_base_url,
        "tool_call_strategy": tool_strategy,
    }
    cluster_agent = agents.setdefault("cluster_worker", {})
    cluster_agent["provider"] = "openai"
    cluster_agent["model"] = effective_model
    cluster_agent["default_channel"] = "console"

    os.environ.setdefault("QUORUM_LOCAL_API_KEY", adapter_config.local_api_key)
    out_cfg = runtime_dir / "agents.runtime.json"
    out_cfg.write_text(json.dumps(raw, indent=2), encoding="utf-8")
    return out_cfg


def _build_claim_tasks(
    clusters: dict[str, list[GitHubIssue]],
    *,
    min_claims: int = 10,
) -> list[dict[str, Any]]:
    """Build >= min_claims verifiable claim prompts from real openminion issues."""
    tasks: list[dict[str, Any]] = []
    # First: cluster-level synthesis claims, one per chunk of 5 issues, so every fetched issue is in a claim.
    # The first chunk keeps the plain `cluster-<name>` id the digest reads its disposition from.
    chunks = [(name, items[i:i + 5], i // 5) for name, items in clusters.items() for i in range(0, len(items), 5)]
    for cluster_name, chunk, part in chunks:
        issue_nums = [i.number for i in chunk]
        # Title plus the full body (capped per issue), so the miners see the traceback, file or flag
        # the reporter named, however deep in the report it sits.
        snippets = "\n".join(f"#{i.number}: {i.title}\n{issue_body_text(i.body)}" for i in chunk)
        tasks.append({
            "claim_id": f"cluster-{cluster_name}" + (f"-{part + 1}" if part else ""),
            "cluster_name": cluster_name,
            "issue_numbers": issue_nums,
            "prompt": (
                f"Summarize the OpenMinion SDK issue cluster '{cluster_name}' in one crisp "
                f"factual sentence naming the affected subsystem and issue numbers. Judge the priority from "
                f"what the reports say (a crash, data loss or security hole is P1), and make next_action "
                f"one step that names a file, function, config key or command from these reports:\n{snippets}"
            ),
        })

    # Next: individual issue verification claims until we have >= min_claims.
    flat = [(cname, iss) for cname, items in clusters.items() for iss in items]
    idx = 0
    while len(tasks) < min_claims and idx < len(flat):
        cname, iss = flat[idx]
        idx += 1
        tasks.append({
            "claim_id": f"issue-{iss.number}",
            "cluster_name": cname,
            "issue_numbers": [iss.number],
            "prompt": (
                f"State in one factual sentence what OpenMinion issue #{iss.number} reports "
                f"and its immediate operational impact. Title: {iss.title}. "
                f"Excerpt: {iss.body[:220]}"
            ),
        })
    return tasks


def _make_approval_handler(
    mode: ApprovalMode,
    interactive_prompt: Callable[[str], str] | None = None,
) -> Callable[[ConsensusResult], tuple[str, str]]:
    """Return an explicit approval decision handler mirroring OpenMinion's resolve_approval."""
    def _decide(draft: ConsensusResult) -> tuple[str, str]:
        approval_id = f"apr-{draft.claim_id}-{uuid.uuid4().hex[:6]}"
        if mode == "allow_once":
            return "allow_once", approval_id
        if mode == "deny":
            return "deny", approval_id
        if interactive_prompt is not None:
            reply = interactive_prompt(
                f"Split vote on {draft.claim_id} (score={draft.agreement_score:.2f}). "
                f"Approve with allow_once or deny? [allow_once/deny]: "
            )
            cleaned = reply.strip().lower()
            return ("allow_once" if cleaned in {"y", "yes", "allow", "allow_once"} else "deny"), approval_id
        return "deny", approval_id

    return _decide


def _load_existing_claims(run_jsonl: Path) -> list[ConsensusResult]:
    if not run_jsonl.exists():
        return []
    records: list[ConsensusResult] = []
    for line in run_jsonl.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        records.append(ConsensusResult.model_validate_json(line))
    return records


def _append_claim_record(run_jsonl: Path, record: ConsensusResult) -> None:
    run_jsonl.parent.mkdir(parents=True, exist_ok=True)
    with run_jsonl.open("a", encoding="utf-8") as fh:
        fh.write(record.model_dump_json() + "\n")


def _write_disagreement_artifacts(
    *,
    records: list[ConsensusResult],
    out_dir: Path,
) -> tuple[Path, Path]:
    """Publish the Per-Call Miner Disagreement Table (markdown + JSON)."""
    total = len(records)
    splits = sum(1 for r in records if r.retried or r.status in ("UNVERIFIED", "OVERRIDDEN"))
    fallbacks = sum(1 for r in records if r.status == "FALLBACK")
    timeouts = sum(1 for r in records if r.status == "TIMEOUT")
    avg_score = round(sum(r.agreement_score for r in records) / total, 4) if total else 0.0

    summary = {
        "total_calls": total,
        "split_calls": splits,
        "split_rate": round(splits / total, 4) if total else 0.0,
        "fallback_calls": fallbacks,
        "timeout_calls": timeouts,
        "mean_agreement_score": avg_score,
        "rows": [
            {
                "call_index": r.call_index,
                "claim_id": r.claim_id,
                "cluster": r.cluster_name,
                "agreement_score": r.agreement_score,
                "retried": r.retried,
                "status": r.status,
                "approval_decision": r.approval_decision,
                "miner_models": [m.model for m in r.miners],
                "request_ids": r.request_ids,
                "disagreement_reason": r.disagreement_reason,
            }
            for r in records
        ],
    }
    json_path = out_dir / "disagreement_table.json"
    json_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    md_lines = [
        "# Per-Call Miner Disagreement Table",
        "",
        f"- Total calls: `{total}` | Split/retried calls: `{splits}` (`{summary['split_rate']*100:.1f}%`) | "
        f"Mean agreement: `{avg_score:.3f}` | Fallbacks: `{fallbacks}` | Timeouts: `{timeouts}`",
        "",
        "| Call | Claim | Cluster | Score | Retried | Status | Approval | Request IDs | Notes |",
        "|---:|---|---|---:|---|---|---|---|---|",
    ]
    for r in records:
        rids = ", ".join(r.request_ids[:3]) or "-"
        note = r.disagreement_reason or r.standin_reason or "consensus agreed"
        md_lines.append(
            f"| {r.call_index} | `{r.claim_id}` | `{r.cluster_name}` | {r.agreement_score:.2f} | "
            f"{'yes' if r.retried else 'no'} | **{r.status}** | `{r.approval_decision}` | `{rids}` | {note[:90]} |"
        )
    md_path = out_dir / "disagreement_table.md"
    md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    return md_path, json_path


# Priority rule (written here, quoted in every triage row). Each cluster gets an evidence score:
#   severity of the worst issue: crash / data loss / security words +3, an error class or traceback +2,
#     wrong-behaviour words (silently, dropped, ignored, mismatch) +1;
#   a second issue with severity words +1 (several reports of harm);
#   a reproduction in any issue (steps to reproduce, code block, traceback, `python -c`) +1;
#   five or more reports in the cluster +1;
#   a docs / polish cluster -2;
#   the miners' voted priority: P1 +1, P2 0, P3 -1.
# Score >= 5 -> P1, 2..4 -> P2, below 2 -> P3.
_SEVERITY_EVIDENCE = (
    (3, re.compile(
        r"\b(crash(?:es|ed)?|data loss|security-relevant|security hole|bypass(?:es)?|overwrites?"
        r"|corrupt\w*|leaks?)\b", re.IGNORECASE)),
    (2, re.compile(r"\b(traceback|\w*(?:Operational|Provider|JSONDecode|Attribute|Type|Key|Value)Error)\b")),
    (1, re.compile(r"\b(silently|silent|dropped|drops|ignored|ignores|wrong|mismatch\w*)\b", re.IGNORECASE)),
)
_REPRO_EVIDENCE = re.compile(r"steps to reproduce|to reproduce|\brepro\b|```|\bTraceback\b|python -c|>>>", re.IGNORECASE)
_DOCS_CLUSTERS = ("docs_and_dx",)
_VOTE_POINTS = {"P1": 1, "P2": 0, "P3": -1}


def _priority_evidence(items: list[GitHubIssue]) -> list[tuple[int, int, str]]:
    """(weight, issue number, matched word) per issue with severity words, the most severe first."""
    found: list[tuple[int, int, str]] = []
    for iss in items:
        text = f"{iss.title} {issue_body_text(iss.body)}"
        for weight, pattern in _SEVERITY_EVIDENCE:
            m = pattern.search(text)
            if m:
                found.append((weight, iss.number, m.group(1)))
                break
    return sorted(found, key=lambda f: -f[0])


def _priority_from_evidence(cname: str, items: list[GitHubIssue], voted: str = "") -> tuple[str, int, list[str]]:
    """(P1/P2/P3, score, reasons) by the rule above; every point is listed as a reason."""
    score, reasons = 0, []
    sev = _priority_evidence(items)
    if sev:
        w, n, word = sev[0]
        score += w
        reasons.append(f"#{n} says '{word}' +{w}")
        if len(sev) > 1:
            score += 1
            reasons.append(f"#{sev[1][1]} also says '{sev[1][2]}' +1")
    repro = next((i.number for i in items if _REPRO_EVIDENCE.search(i.body or "")), None)
    if repro is not None:
        score += 1
        reasons.append(f"repro in #{repro} +1")
    if len(items) >= 5:
        score += 1
        reasons.append(f"{len(items)} reports +1")
    if cname in _DOCS_CLUSTERS:
        score -= 2
        reasons.append("docs cluster -2")
    if voted in _VOTE_POINTS:
        score += _VOTE_POINTS[voted]
        reasons.append(f"voted {voted} {_VOTE_POINTS[voted]:+d}")
    level = "P1" if score >= 5 else "P2" if score >= 2 else "P3"
    return level, score, reasons


ActionRetry = Callable[[str, list[GitHubIssue], list[str]], tuple[str, str]]
# A rejected action is retried at most this many times, each time by the next miner in the roster.
ACTION_RETRY_ATTEMPTS = 3


def _build_maintainer_triage_rows(
    clusters: dict[str, list[GitHubIssue]] | None,
    records: list[ConsensusResult],
    cluster_summaries: dict[str, dict[str, Any]] | None = None,
    action_retry: ActionRetry | None = None,
) -> list[dict[str, str]]:
    """Build per-cluster triage rows from the cluster_worker summary of each cluster and the consensus verdicts.

    Priority is the evidence score of ``_priority_from_evidence`` (the miners' vote is one input) and
    the row lists every point. The action must name a file, function, command or issue number taken
    from the cluster's own issue text and pass ``action_rejection_reason`` (no summary restated, no
    bare path, no "no action"): the voted next_action, else the subagent's recommended_action, else
    up to ``ACTION_RETRY_ATTEMPTS`` retries through ``action_retry`` (real model calls told which
    names the issues use), else an honest note. A model answer is never rewritten.
    """
    subsystem_paths = {
        "providers_and_llm": "openminion/modules/llm/providers/",
        "cli_and_doctor": "openminion/cli/ & services/health/probes.py",
        "config_and_storage": "openminion/base/config/ & storage/",
        "tools_and_security": "openminion/modules/tool/ & policy/",
        "memory_and_runtime": "openminion/modules/memory/ & runtime/",
        "ci_and_release": ".github/workflows/ & packaging/",
        "docs_and_dx": "docs/",
    }
    rec_by_cluster: dict[str, list[ConsensusResult]] = {}
    for rec in records:
        rec_by_cluster.setdefault(rec.cluster_name, []).append(rec)

    rows: list[dict[str, str]] = []
    source_clusters = clusters or {}
    for cname, items in source_clusters.items():
        subsys = subsystem_paths.get(cname, f"openminion/{cname}")
        top_links = ", ".join(f"[#{i.number}]({i.url})" for i in items[:4])
        crecs = rec_by_cluster.get(cname, [])
        # Priority and next action come from the miners' vote; the cluster claim (first record) wins,
        # then any verified claim of the cluster. The keyword guess is only a labelled guess.
        voted = sorted(
            (r for r in crecs if r.priority),
            key=lambda r: (r is not crecs[0], r.status not in ("VERIFIED", "FALLBACK")),
        )
        vp = voted[0].priority if voted else ""
        level, score, reasons = _priority_from_evidence(cname, items, vp)
        vote_note = f"; voted {vp} {voted[0].priority_votes or '?'}" if voted else "; not voted"
        if voted and voted[0].priority_disputed:
            vote_note += f", priority disputed: {voted[0].priority_breakdown}"
        prio = f"{level} (evidence score {score}: {', '.join(reasons) or 'no severity words'}{vote_note})"

        evidence_text = " ".join(f"{i.title} {i.body}" for i in items)
        numbers = {i.number for i in items}
        summary = (cluster_summaries or {}).get(cname) or {}
        names = evidence_names([f"{i.title} {i.body}" for i in items])[:12]
        # The cluster's summary sentences: an action made of their words tells a maintainer nothing new.
        summaries = [r.agreed_text or "" for r in crecs] + [str(summary.get("summary") or "")]

        def _accept(text: str) -> str:
            if action_rejection_reason(text, summaries=summaries, names=names):
                return ""
            return grounded_in(text, evidence_text, numbers) if is_specific_action(text) or "#" in text else ""

        candidates = [(r.next_action, "miner vote") for r in voted]
        candidates.append((str(summary.get("recommended_action") or ""), "cluster_worker"))
        action, source = "", ""
        for text, src in candidates:
            anchor = _accept(text)
            if anchor:
                action, source = text, f"{src}; names `{anchor}` from the issues"
                break
        attempts = 0
        while not action and action_retry is not None and attempts < ACTION_RETRY_ATTEMPTS:
            attempts += 1
            retry_text, retry_model = action_retry(cname, items, names)
            anchor = _accept(retry_text)
            if anchor:
                action, source = retry_text, f"retry by {retry_model}; names `{anchor}` from the issues"
        if action:
            action = f"({source}) {action}"
        else:
            # Nothing usable named in the issue text: say so and point at the code, never a stock fix.
            tried = f" (retried {attempts} times)" if attempts else ""
            action = (f"No grounded action: no miner answer named a file, function, command or issue of this "
                      f"cluster as a step to take{tried}; start at `{subsys}`.")

        # The disposition follows the cluster's own claim; split per-issue claims are listed beside it
        # so one disputed issue never turns a verified cluster into HOLD.
        cluster_rec = next((r for r in crecs if r.claim_id == f"cluster-{cname}"), crecs[0] if crecs else None)
        held_issues = [r for r in crecs if r is not cluster_rec and r.status in ("UNVERIFIED", "OVERRIDDEN")]
        held_note = ""
        if held_issues:
            held_nums = ", ".join(f"#{n}" for r in held_issues for n in (r.issue_numbers or [])[:1]) or "per-issue claims"
            held_note = f" Split, held for review: {held_nums}."
        if cluster_rec is None:
            disposition = "QUEUED — Pending consensus verification."
        elif cluster_rec.status == "UNVERIFIED":
            hold_detail = cluster_rec.disagreement_reason or "split or rejected validation"
            disposition = f"HOLD — {hold_detail} (`UNVERIFIED`; human review required).{held_note}"
        elif cluster_rec.status == "OVERRIDDEN":
            disposition = (f"OVERRIDE/HOLD — miners split (score={cluster_rec.agreement_score:.2f} < "
                           f"{cluster_rec.threshold:.2f}); an operator allowed it once (`OVERRIDDEN`), "
                           f"not consensus-verified; human-owned.{held_note}")
        elif cluster_rec.status == "TIMEOUT":
            disposition = f"QUEUED — miners timed out (`TIMEOUT`); re-run before acting.{held_note}"
        else:
            val_note = f", validate={cluster_rec.validate_verdict}" if cluster_rec.validate_verdict else ""
            ready = "Ready for targeted fix PR" if cluster_rec.status == "VERIFIED" else "FALLBACK (stand-in vote), confirm before acting"
            disposition = (f"TRIAGED ({cluster_rec.status}, score={cluster_rec.agreement_score:.2f}{val_note}) — "
                           f"{ready}.{held_note}")
        rows.append({
            "cluster": cname,
            "priority": prio,
            "subsystem": subsys,
            "links": top_links or "-",
            "action": action,
            "disposition": disposition,
        })
    return rows


def _vote_summary(r: ConsensusResult) -> str:
    portal = sum(1 for m in r.miners if m.source == "cortensor_portal")
    fb = sum(1 for m in r.miners if m.miner_id.startswith(("STANDIN-", "FALLBACK-")))
    route = f" ({portal} Portal, {fb} FALLBACK)" if portal or fb else ""
    return f"{len(r.miners)} miners{route}, score={r.agreement_score:.2f}, retried={r.retried}"


def status_changes(prior_claims: dict[str, str], records: list[ConsensusResult]) -> str:
    """Compare this run's claim statuses with the ones recalled from the MemoryBundle."""
    changed = [f"`{r.claim_id}` {prior_claims[r.claim_id]} -> {r.status}"
               for r in records if r.claim_id in prior_claims and prior_claims[r.claim_id] != r.status]
    new = [f"`{r.claim_id}`" for r in records if r.claim_id not in prior_claims]
    parts = ["; ".join(changed) if changed else f"no claim changed status ({len(records) - len(new)} compared)"]
    if new:
        parts.append(f"new claims: {', '.join(new)}")
    return ". ".join(parts) + "."


def _build_digest_report(
    *,
    repo: str,
    session_id: str,
    records: list[ConsensusResult],
    out_dir: Path,
    prior_memory_note: str | None = None,
    prior_claims: dict[str, str] | None = None,
    prior_session: str | None = None,
    cluster_summaries: dict[str, dict[str, Any]] | None = None,
    clusters: dict[str, list[GitHubIssue]] | None = None,
    action_retry: ActionRetry | None = None,
) -> tuple[IssueDigestReport, dict[str, str]]:
    """Build the digest report and return it with the file contents; the caller writes them through the gate."""
    claims: list[DigestClaim] = []
    for r in records:
        if r.status == "UNVERIFIED":
            stmt = f"[UNVERIFIED] {r.agreed_text or 'Split miner consensus denied by operator.'}"
        elif r.status == "OVERRIDDEN":
            stmt = (f"[OVERRIDDEN] {r.agreed_text or 'Split miner consensus.'} "
                    f"(operator allow_once at score {r.agreement_score:.2f} < {r.threshold:.2f}; not consensus)")
        elif r.status == "TIMEOUT":
            stmt = f"[TIMEOUT] Turn exceeded budget ({r.disagreement_reason}); queued for resume."
        elif r.status == "FALLBACK":
            stmt = f"[FALLBACK] {r.agreed_text}"
        else:
            stmt = r.agreed_text

        attached = [
            {
                "miner_id": m.miner_id,
                "model": m.model,
                "request_id": m.request_id,
                "source": m.source,
                "output": m.output,
            }
            for m in r.miners
        ]
        claims.append(
            DigestClaim(
                claim_id=r.claim_id,
                call_index=r.call_index,
                cluster_name=r.cluster_name,
                issue_numbers=r.issue_numbers,
                statement=stmt,
                status=r.status,
                agreement_score=r.agreement_score,
                miner_vote_summary=_vote_summary(r),
                request_ids=r.request_ids,
                approval_decision=r.approval_decision,
                validate_verdict=r.validate_verdict,
                validate_request_id=r.validate_request_id,
                attached_miner_outputs=attached if r.status in {"UNVERIFIED", "OVERRIDDEN", "FALLBACK"} else [],
            )
        )

    total = len(records)
    verified = sum(1 for r in records if r.status == "VERIFIED")
    unverified = sum(1 for r in records if r.status == "UNVERIFIED")
    fallback = sum(1 for r in records if r.status == "FALLBACK")
    overridden = sum(1 for r in records if r.status == "OVERRIDDEN")
    timeout = sum(1 for r in records if r.status == "TIMEOUT")
    splits = sum(1 for r in records if r.retried or r.status in ("UNVERIFIED", "OVERRIDDEN"))
    used_fb = fallback > 0
    fb_reason = next((r.standin_reason for r in records if r.standin_reason), None)

    md_path = out_dir / "digest.md"
    wb_path = out_dir / "workbench.html"

    report = IssueDigestReport(
        repo=repo,
        session_id=session_id,
        generated_at=_utc_now(),
        used_standin=used_fb,
        standin_reason=fb_reason,
        total_claims=total,
        verified_count=verified,
        unverified_count=unverified,
        fallback_count=fallback,
        overridden_count=overridden,
        timeout_count=timeout,
        split_rate=round(splits / total, 4) if total else 0.0,
        claims=claims,
        markdown_path=str(md_path),
        workbench_path=str(wb_path),
    )

    miner_roster: dict[str, str] = {}
    for rec in records:
        for mv in rec.miners:
            miner_roster.setdefault(mv.miner_id, mv.model)
    roster_text = ", ".join(f"`{mid}` -> `{mod}`" for mid, mod in sorted(miner_roster.items())) or "none"

    md_lines = [
        f"# Quorum Weekly Issue Digest: `{repo}`",
        "",
        f"> **{report.notice}**",
        "",
        f"- **Session ID:** `{session_id}`",
        f"- **Generated:** `{report.generated_at}`",
        f"- **Counts:** `{total}` claims | `{verified}` VERIFIED | `{unverified}` UNVERIFIED | `{overridden}` OVERRIDDEN | `{fallback}` FALLBACK | `{timeout}` TIMEOUT",
        f"- **Miner Roster ({len(set(miner_roster.values()))} distinct models):** {roster_text}",
    ]
    portal_total = sum(1 for r in records for m in r.miners if m.source == "cortensor_portal")
    portal_fb = sum(1 for r in records for m in r.miners if m.miner_id.startswith(("STANDIN-", "FALLBACK-")))
    if portal_total or portal_fb:
        md_lines.append(
            f"- **Cortensor Portal route:** `{portal_total}` final votes answered by Portal models "
            f"(api.cortensor.app, gw-… request ids below); `{portal_fb}` slot votes fell back to local "
            "open models and are stamped `FALLBACK`."
        )
        if used_fb:
            md_lines.append(f"- **FALLBACK NOTICE:** Portal slot(s) fell back ({fb_reason}); claims with any FALLBACK vote are marked `FALLBACK`, never `VERIFIED`.")
    elif used_fb:
        md_lines.append(f"- **FALLBACK NOTICE:** Cortensor router unreachable ({fb_reason}); local open models used across miner slots and every fallback line stamped `FALLBACK`.")
    if prior_memory_note:
        md_lines.append(f"- **Recalled from OpenMinion MemoryBundle:** {prior_memory_note}")
    if prior_claims:
        md_lines.append(f"- **Changed since last run (`{prior_session}`):** " + status_changes(prior_claims, records))
    if cluster_summaries:
        md_lines.extend([
            "",
            "## Subagent Cluster Synthesis (parent turn -> `Handoff` `delegate_cluster_summary` -> `cluster_worker` / `IssueClusterSummary`)",
        ])
        for cname, summ in cluster_summaries.items():
            md_lines.extend([
                "",
                f"### `{cname}` (issues `{summ.get('issue_numbers')}`, via `{summ.get('via', 'handoff')}`)",
                f"- **Headline:** {summ.get('headline')}",
                f"- **Key Theme:** {summ.get('key_theme')}",
                f"- **Recommended Action:** {summ.get('recommended_action')}",
            ])
    triage_rows = _build_maintainer_triage_rows(clusters, records, cluster_summaries=cluster_summaries,
                                                 action_retry=action_retry)
    if triage_rows:
        md_lines.extend([
            "",
            "## Maintainer Triage Matrix (Actionable Next Steps & Decisions)",
            "",
            "| Cluster | Priority | Affected SDK Component | Issue Links | Concrete Next Action | Triage Disposition |",
            "|---|---|---|---|---|---|",
        ])
        for row in triage_rows:
            md_lines.append(
                f"| `{row['cluster']}` | **{row['priority']}** | `{row['subsystem']}` | {row['links']} | {row['action']} | {row['disposition']} |"
            )
    md_lines.append("")
    md_lines.append("## Claims")
    md_lines.append("")
    for c in claims:
        md_lines.append(
            f"### {c.call_index}. `{c.claim_id}` — **{c.status}** (agreement `{c.agreement_score:.2f}`, `{c.miner_vote_summary}`)"
        )
        md_lines.append(f"{c.statement}")
        validate_info = (
            f" | Validate: `{c.validate_verdict}` (`{c.validate_request_id}`)"
            if c.validate_verdict or c.validate_request_id
            else ""
        )
        md_lines.append(
            f"- Request IDs: `{', '.join(c.request_ids) or 'none'}` | Approval: `{c.approval_decision}`{validate_info}"
        )
        if c.attached_miner_outputs:
            md_lines.append("- Attached Miner Outputs:")
            for mo in c.attached_miner_outputs:
                md_lines.append(
                    f"  - `{mo['miner_id']}` (`{mo['model']}`, `{mo['source']}`, `{mo['request_id']}`): {mo['output']}"
                )
        md_lines.append("")

    contents = {
        md_path.name: "\n".join(md_lines),
        "digest.json": report.model_dump_json(indent=2),
        wb_path.name: render_workbench_html(report=report, records=records),
    }
    return report, contents


def _register_tool_functions(runtime: APIRuntime, tool_fns: list[Any], risk_scope: ExitStack) -> list[str]:
    """Register `@tool` functions on the runtime ToolRegistry for this run.

    The public `openminion.tool` decorator gives each function's `tool_family_spec()`.
    The rest uses OpenMinion internals, because the SDK has no public "add tool to a
    running APIRuntime" call: `openminion.modules.tool.framework.derive_tool_specs`,
    the registry's `exposure_service.register_profiles`/`unregister_profiles`,
    `ToolRegistry.add`/`unregister`, and `runtime.action_policy.temporary_tool_risks`
    (PolicyCtl) to scope the tool risks. Everything added here is removed again when
    `risk_scope` closes.
    """
    from openminion.modules.tool.framework import derive_tool_specs

    registry = runtime.tools
    active: dict[str, Any] = {}
    for fn in tool_fns:
        family = fn.tool_family_spec()
        profile_ids = list(registry.exposure_service.register_profiles(family.exposure_profiles) or ())
        if profile_ids:
            risk_scope.callback(registry.exposure_service.unregister_profiles, profile_ids)
        for spec in derive_tool_specs(family):
            if spec.name not in registry.list():
                spec.prompt_visible_runtime_name = True
                registry.add(spec)
                risk_scope.callback(registry.unregister, spec.name)
            active[spec.name] = registry.get(spec.name)
    if active:
        risk_scope.enter_context(runtime.action_policy.temporary_tool_risks(active))
    return list(active)


def _gated_write(
    runtime: APIRuntime,
    *,
    sid: str,
    out_dir: Path,
    filename: str,
    content: str,
    allow: bool,
    sdk_events: list[dict[str, Any]],
    approval_records: list[dict[str, Any]],
) -> bool:
    """Write one output file only through the PolicyCtl-gated `write_issue_digest` tool.

    allow=True grants the pending confirmation once and runs the tool with confirm;
    allow=False runs it without a grant, so PolicyCtl blocks it and nothing lands on disk.
    """
    target = out_dir / Path(filename).name
    if target.exists():
        target.unlink()
    args = {"filename": filename, "content": content}
    inv = {"tool": "write_issue_digest", "method": "write_issue_digest", "args": args}
    pctx = {"agent_id": "quorum", "session_id": sid}
    decision = runtime.action_policy.check(inv, pctx)
    grant_id = None
    if allow and decision.decision == "REQUIRE_CONFIRM":
        grant_id = runtime.action_policy.create_grant_from_confirmation(invocation=inv, ctx=pctx, action="allow_once")
    ctx = ToolExecutionContext(
        channel="console", target="quorum", session_id=sid, tool_registry=runtime.tools, confirm=allow
    )
    batch = runtime.tools.execute_calls(
        [ProviderToolCall(id=f"call-write-{filename}-{sid}", name="write_issue_digest", arguments=args)],
        context=ctx,
    )
    result = batch.results[0] if batch.results else None
    written = target.exists()
    record = {
        "tool_name": "write_issue_digest",
        "filename": filename,
        "initial_policy_decision": decision.decision,
        "decision": "allow_once" if allow else "deny",
        "grant_id": grant_id,
        "tool_ok": bool(result and result.ok),
        "blocked_error": None if (result and result.ok) else (result.error if result else "no result"),
        "file_written": written,
    }
    approval_records.append(record)
    sdk_events.append({"event": "digest.write_allowed" if allow else "digest.write_denied", **record})
    return written


GATED_DIGEST_FILENAME = "gated_verified_digest.md"


def _think_off() -> str:
    """Qwen3 spends its whole token budget on hidden reasoning unless told /no_think, leaving empty content."""
    return " /no_think" if "qwen3" in os.environ.get("QUORUM_LOCAL_MODEL", "").lower() else ""


HELD_CLAIMS_FILENAME = "held_claims.md"
WRITABLE_STATUSES = ("VERIFIED", "OVERRIDDEN")


def _gate_rows(records: list[ConsensusResult]) -> tuple[list[ConsensusResult], list[ConsensusResult]]:
    """Per-claim gate: (written, held). VERIFIED and OVERRIDDEN claims may be written; every other
    status (UNVERIFIED, TIMEOUT, FALLBACK, errors, unknown) is held for review, never dropped."""
    written = [r for r in records if r.status in WRITABLE_STATUSES]
    held = [r for r in records if r.status not in WRITABLE_STATUSES]
    return written, held


def _priority_flag(r: ConsensusResult) -> str:
    """Visible note when the miners agreed on the claim but not on its priority."""
    return f" [priority disputed: {r.priority_breakdown}]" if r.priority_disputed else ""


def _gated_row(r: ConsensusResult) -> str:
    if r.status == "OVERRIDDEN":
        return f"- [OVERRIDDEN: operator allow_once, not consensus-verified] {r.claim_id}{_priority_flag(r)}: {r.agreed_text}"
    return f"- [VERIFIED] {r.claim_id}{_priority_flag(r)}: {r.agreed_text}"


def _gated_content(records: list[ConsensusResult]) -> str:
    written, held = _gate_rows(records)
    lines = [_gated_row(r) for r in written]
    if held:
        lines.append(f"<!-- {len(held)} claim(s) held for review in {HELD_CLAIMS_FILENAME}; not written here -->")
    return "\n".join(lines) + "\n"


def _write_held_claims(out_dir: Path, records: list[ConsensusResult]) -> int:
    """Held claims go to their own file with their real status; they are never shown as settled."""
    target = out_dir / HELD_CLAIMS_FILENAME
    _, held = _gate_rows(records)
    if not held:
        if target.exists():
            target.unlink()
        return 0
    lines = ["# Held claims (not settled; human review required)", ""]
    for r in held:
        nums = ", ".join(f"#{n}" for n in (r.issue_numbers or []))
        cmp = "<" if r.agreement_score < r.threshold else ">="
        why = f"; held because {r.disagreement_reason}" if r.disagreement_reason else ""
        lines.append(f"- [{r.status}: held] {r.claim_id}{_priority_flag(r)} ({nums}) score {r.agreement_score:.2f} "
                     f"{cmp} threshold {r.threshold:.2f}{why}: {r.agreed_text}")
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(held)


def _make_write_approval_callback(
    *,
    runtime: APIRuntime,
    records: list[ConsensusResult],
    pctx: dict[str, Any],
    decisions: list[dict[str, Any]],
    expected_args: dict[str, Any],
    prepared_digests: dict[str, str] | None = None,
) -> Callable[[str, dict[str, Any], str], bool]:
    """OpenMinion approval_callback(tool_name, args, approval_id) -> bool, decided by PolicyCtl and consensus status.

    Approves at most once, and only the exact write the gate prepared (same filename and content). A call
    that names the file and leaves content empty resolves to the prepared digest, as the tool does.
    """

    def _approve(tool_name: str, args: dict[str, Any], approval_id: str) -> bool:
        inv = {"tool": tool_name, "method": tool_name, "args": dict(args)}
        policy = runtime.action_policy.check(inv, pctx)
        resolved = dict(args)
        if not resolved.get("content") and prepared_digests:
            prepared = prepared_digests.get(Path(str(resolved.get("filename", ""))).name)
            if prepared is not None:
                resolved["content"] = prepared
        approved = (
            tool_name == "write_issue_digest"
            and resolved == expected_args
            and policy.decision in {"REQUIRE_CONFIRM", "ALLOW"}
            and not any(d["approved"] for d in decisions)
            and bool(_gate_rows(records)[0])
        )
        decisions.append({
            "tool_name": tool_name,
            "approval_id": approval_id,
            "policy_decision": policy.decision,
            "approved": approved,
        })
        return approved

    return _approve


def _run_claim_summary_step(
    *,
    runtime: APIRuntime,
    records: list[ConsensusResult],
    out_dir: Path,
    sid: str,
    read_ctx: ToolExecutionContext,
    run_sdk_turn: bool,
    timeout_s: float,
    sdk_events: list[dict[str, Any]],
    sdk_turn_summary: dict[str, Any],
    approval_records: list[dict[str, Any]],
    prepared_digests: dict[str, str] | None = None,
) -> None:
    """Summarise the claims through Agent(output_type=IssueClusterSummary) with an approval_callback gate.

    With a model (run_sdk_turn) the SDK runtime calls the callback when the agent invokes the
    WRITE_SAFE+dangerous write_issue_digest tool; the SDK validates the structured output and a
    malformed summary is rejected (any gated file is removed). Without a model the same callback
    decides the PolicyCtl confirmation directly.
    """
    gated_target = out_dir / GATED_DIGEST_FILENAME
    if gated_target.exists():
        gated_target.unlink()
    gated_content = _gated_content(records)
    written_rows, held_rows = _gate_rows(records)
    sdk_turn_summary["gated_rows_written"] = len(written_rows)
    sdk_turn_summary["gated_rows_held"] = _write_held_claims(out_dir, records)
    if held_rows:
        sdk_events.append({
            "event": "claims.held_for_review",
            "held_path": str(out_dir / HELD_CLAIMS_FILENAME),
            "claims": [{"claim_id": r.claim_id, "status": r.status} for r in held_rows],
        })
    write_args = {"filename": GATED_DIGEST_FILENAME, "content": gated_content}
    # The agent names the file; the tool writes the digest built here from the verified rows, so a small
    # local model never has to retype the whole digest inside its tool call.
    prepared = prepared_digests if prepared_digests is not None else {}
    prepared[GATED_DIGEST_FILENAME] = gated_content
    inv = {"tool": "write_issue_digest", "method": "write_issue_digest", "args": write_args}
    pctx = {"agent_id": "quorum", "session_id": sid}
    policy_decision = runtime.action_policy.check(inv, pctx)
    sdk_turn_summary["approval_gate_exercised"] = True
    sdk_turn_summary["digest_written_by"] = "direct_gate_no_model"
    decisions: list[dict[str, Any]] = []
    approve = _make_write_approval_callback(
        runtime=runtime, records=records, pctx=pctx, decisions=decisions, expected_args=write_args,
        prepared_digests=prepared,
    )
    approval_id = (
        policy_decision.approval_id
        or getattr(policy_decision.confirm_request, "invocation_id", None)
        or f"apr-write-{sid}"
    )

    if run_sdk_turn:
        summary_agent = Agent(
            agent_id="quorum",
            runtime=runtime,
            name="claim_summary",
            session_id=sid,
            instructions=(
                "Call write_issue_digest exactly once with only the filename you are given (leave content "
                "out: the tool writes the digest prepared from the verified rows). "
                "Then return ONLY a single raw JSON object matching IssueClusterSummary with keys: "
                "cluster_name (string), issue_numbers (list of ints), headline (string), "
                "key_theme (string), recommended_action (string)." + _think_off()
            ),
            output_type=IssueClusterSummary,
            tools=["write_issue_digest"],
            forced_tools=["write_issue_digest"],
        )
        message = json.dumps({"write_issue_digest": {"filename": GATED_DIGEST_FILENAME}, "claims": [
            {"claim_id": r.claim_id, "cluster": r.cluster_name, "status": r.status,
             "issue_numbers": r.issue_numbers, "text": r.agreed_text}
            for r in records
        ]}, ensure_ascii=True)
        sdk_events.append({"event": "claim_summary.turn", "agent": summary_agent.name, "session_id": sid})
        json_only_agent: Agent | None = None
        for attempt in (1, 2):
            if json_only_agent is None:
                decisions.clear()
            turn_agent = json_only_agent or summary_agent
            try:
                result = turn_agent.run(
                    message, session_id=sid, timeout_seconds=int(timeout_s), approval_callback=approve
                )
            except AgentOutputValidationError as exc:
                result = None
                reject_reason = f"output_validation: {str(exc)[:160]}"
                raw_head = str(getattr(exc, "raw_text", "") or "")[:300]
            except (ProviderError, TurnTimeoutError, RuntimeError, OSError) as exc:
                result = None
                reject_reason = f"{type(exc).__name__}: {str(exc)[:160]}"
                raw_head = ""
            else:
                reject_reason = (
                    "" if isinstance(getattr(result, "output", None), IssueClusterSummary)
                    else "output is not an IssueClusterSummary"
                )
                raw_head = ""
            if attempt == 2 or not reject_reason:
                break
            if reject_reason.startswith("output_validation") and decisions:
                # The turn's own write_issue_digest call already went through the approval callback (and, when
                # approved, wrote the file); only its closing JSON failed. The retry asks the same session for the
                # summary JSON alone, with no tools, so the gated write is neither repeated nor replaced.
                if "closure judgment unavailable" in raw_head:
                    # The SDK's own closure judge failed (act_closure_unverified) after the tool ran. The judge did
                    # NOT pass; the write is checked against the gate's own record instead, and stamped as such.
                    sdk_events.append({
                        "event": "claim_summary.closure_unverified_checked_by_gate_record",
                        "closure_judge_passed": False,
                        "gate_decisions": [bool(d["approved"]) for d in decisions],
                        "file_written": gated_target.exists(),
                        "file_matches_gated_rows": gated_target.exists()
                        and gated_target.read_text(encoding="utf-8") == prepared.get(GATED_DIGEST_FILENAME),
                    })
                sdk_events.append({
                    "event": "claim_summary.retry_json_only_after_tool_call", "reason": reject_reason,
                    "raw_reply_head": raw_head, "tool_call_decisions": len(decisions),
                    "file_written": gated_target.exists(),
                })
                json_only_agent = Agent(
                    agent_id="quorum",
                    runtime=runtime,
                    name="claim_summary",
                    session_id=sid,
                    instructions=(
                        "The write_issue_digest call is done. Do not call any tool. Return ONLY a single raw JSON "
                        "object (no prose, no code fences) matching IssueClusterSummary with keys: cluster_name "
                        "(string), issue_numbers (list of ints), headline (string), key_theme (string), "
                        "recommended_action (string)." + _think_off()
                    ),
                    output_type=IssueClusterSummary,
                )
                message = json.dumps({"claims": json.loads(message)["claims"]}, ensure_ascii=True)
                continue
            # One retry with a stricter instruction that shows the model why its reply failed; the write args stay ours.
            sdk_events.append({
                "event": "claim_summary.retry_after_validation_error" if reject_reason.startswith("output_validation")
                else "claim_summary.retry_after_provider_error",
                "reason": reject_reason,
                "raw_reply_head": raw_head,
            })
            if gated_target.exists():
                gated_target.unlink()
            message = json.dumps({
                "previous_reply_rejected": reject_reason,
                "retry_instruction": (
                    "Make exactly one tool call: write_issue_digest with arguments "
                    f'{{"filename": "{GATED_DIGEST_FILENAME}"}} and nothing else. After the tool result, reply '
                    "with only the IssueClusterSummary JSON object: no prose, no code fences."
                ),
                **json.loads(message),
            }, ensure_ascii=True)
        approved = bool(decisions) and all(d["approved"] for d in decisions)
        # A failed summary (malformed JSON, empty reply, timeout) is rejected and recorded, but it never
        # hides the verified rows: their write still goes through the same callback and PolicyCtl gate.
        fall_through = bool(reject_reason) and result is None
        if reject_reason:
            if gated_target.exists():
                gated_target.unlink()
            sdk_turn_summary["gated_write_permitted"] = False
            sdk_events.append({
                "event": "claim_summary.rejected",
                "agent": summary_agent.name,
                "reason": reject_reason,
                "raw_reply_head": raw_head,
                "file_written": gated_target.exists(),
            })
            approval_records.append({
                "tool_name": "write_issue_digest",
                "initial_policy_decision": policy_decision.decision,
                "decision": "rejected",
                "callback_decisions": list(decisions),
                "file_written": gated_target.exists(),
            })
            if not fall_through:
                return
            decisions.clear()
            sdk_events.append({"event": "claim_summary.direct_gate_after_summary_failure", "reason": reject_reason})
            # The fallback write is stamped in the file and in the events, so it can never pass for the Agent's write.
            # The reason (provider text) stays in sdk_events only.
            write_args = {
                "filename": GATED_DIGEST_FILENAME,
                "content": "<!-- written by the orchestrator fallback: the claim_summary Agent turn failed; "
                           "reason in sdk_events.json -->\n" + gated_content,
            }
            prepared[GATED_DIGEST_FILENAME] = write_args["content"]
            inv = {"tool": "write_issue_digest", "method": "write_issue_digest", "args": write_args}
            approve = _make_write_approval_callback(
                runtime=runtime, records=records, pctx=pctx, decisions=decisions, expected_args=write_args,
                prepared_digests=prepared,
            )
            sdk_turn_summary["digest_written_by"] = "orchestrator_fallback"
            sdk_events.append({
                "event": "claim_summary.fallback_write", "written_by": "orchestrator_fallback", "reason": reject_reason,
            })
        else:
            sdk_turn_summary["digest_written_by"] = "agent_turn" if approved else "not_written_denied"
            _record_summary_turn(
                result=result, summary_agent=summary_agent, approved=approved, decisions=decisions,
                gated_target=gated_target, approval_id=approval_id, policy_decision=policy_decision,
                sdk_events=sdk_events, sdk_turn_summary=sdk_turn_summary, approval_records=approval_records,
            )
            return

    _direct_gated_write(
        runtime=runtime, approve=approve, write_args=write_args, inv=inv, pctx=pctx, sid=sid,
        read_ctx=read_ctx, gated_target=gated_target, approval_id=approval_id, policy_decision=policy_decision,
        sdk_events=sdk_events, sdk_turn_summary=sdk_turn_summary, approval_records=approval_records,
    )


def _record_summary_turn(
    *, result: Any, summary_agent: Agent, approved: bool, decisions: list[dict[str, Any]], gated_target: Path,
    approval_id: str, policy_decision: Any, sdk_events: list[dict[str, Any]],
    sdk_turn_summary: dict[str, Any], approval_records: list[dict[str, Any]],
) -> None:
    sdk_turn_summary["claim_summary"] = result.output.model_dump()
    sdk_turn_summary["tools_executed_count"] += 1 if decisions else 0
    sdk_turn_summary["gated_write_permitted"] = approved and gated_target.exists()
    sdk_events.append({
        "event": "claim_summary.validated",
        "agent": summary_agent.name,
        "run_id": getattr(result, "run_id", None),
        "output_type": "IssueClusterSummary",
    })
    approval_records.append({
        "tool_name": "write_issue_digest",
        "initial_policy_decision": policy_decision.decision,
        "decision": "allow_once" if approved else "deny",
        "callback_decisions": decisions,
        "file_written": gated_target.exists(),
    })
    sdk_events.append({
        "event": "tool.approval_allowed_and_written" if approved else "tool.approval_denied_blocked",
        "tool_name": "write_issue_digest",
        "approval_id": decisions[0]["approval_id"] if decisions else approval_id,
        "written_path" if approved else "blocked_error": (
            str(gated_target) if approved else "Tool execution denied by operator."
        ),
        "file_written": gated_target.exists(),
    })


def _direct_gated_write(
    *, runtime: APIRuntime, approve: Callable[[str, dict[str, Any], str], bool], write_args: dict[str, Any],
    inv: dict[str, Any], pctx: dict[str, Any], sid: str, read_ctx: ToolExecutionContext, gated_target: Path,
    approval_id: str, policy_decision: Any, sdk_events: list[dict[str, Any]],
    sdk_turn_summary: dict[str, Any], approval_records: list[dict[str, Any]],
) -> None:
    if policy_decision.decision != "REQUIRE_CONFIRM":
        return
    if approve("write_issue_digest", write_args, approval_id):
        grant_id = runtime.action_policy.create_grant_from_confirmation(
            invocation=inv, ctx=pctx, action="allow_once"
        )
        after_decision = runtime.action_policy.check(inv, pctx)
        allow_ctx = ToolExecutionContext(
            channel="console",
            target="quorum",
            session_id=sid,
            tool_registry=runtime.tools,
            confirm=True,
        )
        write_batch = runtime.tools.execute_calls(
            [ProviderToolCall(id=f"call-write-{sid}", name="write_issue_digest", arguments=write_args)],
            context=allow_ctx,
        )
        sdk_turn_summary["tools_executed_count"] += 1
        sdk_turn_summary["gated_write_permitted"] = bool(write_batch.results and write_batch.results[0].ok)
        approval_records.append({
            "tool_name": "write_issue_digest",
            "initial_policy_decision": policy_decision.decision,
            "final_policy_decision": after_decision.decision,
            "grant_id": grant_id,
            "decision": "allow_once",
            "file_written": gated_target.exists(),
        })
        sdk_events.append({
            "event": "tool.approval_allowed_and_written",
            "tool_name": "write_issue_digest",
            "grant_id": grant_id,
            "written_path": str(gated_target),
        })
        return
    blocked_batch = runtime.tools.execute_calls(
        [ProviderToolCall(id=f"call-write-blocked-{sid}", name="write_issue_digest", arguments=write_args)],
        context=read_ctx,
    )
    blocked_err = blocked_batch.results[0].error if blocked_batch.results else "Denied"
    approval_records.append({
        "tool_name": "write_issue_digest",
        "initial_policy_decision": policy_decision.decision,
        "approval_id": approval_id,
        "decision": "deny",
        "blocked_error": blocked_err,
        "file_written": gated_target.exists(),
    })
    sdk_events.append({
        "event": "tool.approval_denied_blocked",
        "tool_name": "write_issue_digest",
        "approval_id": approval_id,
        "blocked_error": blocked_err,
        "file_written": gated_target.exists(),
    })


def _run_cluster_handoffs(
    *,
    parent_agent: Agent,
    worker_subagent: Agent,
    clusters: dict[str, list[GitHubIssue]],
    sid: str,
    timeout_s: float,
    resume: bool,
    sdk_events: list[dict[str, Any]],
    sdk_turn_summary: dict[str, Any],
) -> dict[str, dict[str, Any]]:
    """Run one real parent `Agent.run` turn per cluster; each turn dispatches the `Handoff` to cluster_worker.

    If the parent model answers without calling the handoff tool, the worker is run
    directly for that cluster and the event says so (`handoff.parent_direct`).
    """
    handoff_results: list[Any] = []
    original_run = worker_subagent.run

    def _recording_run(message: Any, **kwargs: Any) -> Any:
        result = original_run(message, **kwargs)
        handoff_results.append(result)
        return result

    def _approve_delegation(tool_name: str, args: dict[str, Any], approval_id: str) -> bool:
        # PolicyCtl asks before any tool of unknown reversibility. Only the read-only handoff is
        # allowed here; every other tool the parent might reach for is denied and logged.
        allowed = tool_name == "delegate_cluster_summary"
        sdk_events.append({"event": "handoff.approval", "tool": tool_name, "approval_id": approval_id,
                           "decision": "allow_once" if allowed else "deny"})
        return allowed

    worker_subagent.run = _recording_run  # type: ignore[method-assign]
    summaries: dict[str, dict[str, Any]] = {}
    turns: list[dict[str, Any]] = []
    try:
        for cname, items in clusters.items():
            numbers = [i.number for i in items]
            issue_text = "; ".join(f"#{i.number}: {i.title}" for i in items[:6])
            message = (
                f"Cluster {cname}: issues {issue_text}. Call delegate_cluster_summary with this cluster "
                f"so cluster_worker returns an IssueClusterSummary (cluster_name={cname}, issue_numbers={numbers})."
            )
            before = len(handoff_results)
            via = "handoff"
            try:
                turn = parent_agent.run(message, session_id=sid, timeout_seconds=timeout_s, resume=resume,
                                        approval_callback=_approve_delegation)
                turn_event = {
                    "event": "session.turn",
                    "cluster": cname,
                    "run_id": getattr(turn, "run_id", None),
                    "session_id": getattr(turn, "session_id", None),
                    "thread_id": getattr(turn, "thread_id", None),
                    "run_state": str(getattr(turn, "run_state", "")),
                    "resume": resume,
                }
                sdk_events.append(turn_event)
                turns.append(turn_event)
                if len(handoff_results) == before:
                    via = "parent_direct"
                    sdk_events.append({"event": "handoff.parent_direct", "cluster": cname,
                                       "reason": "parent turn ended without calling delegate_cluster_summary"})
                    worker_subagent.run(message, session_id=f"{sid}-sub", timeout_seconds=timeout_s)
                child = handoff_results[-1]
                output = child.output
                summary = output.model_dump() if isinstance(output, IssueClusterSummary) else {
                    "cluster_name": cname, "issue_numbers": numbers, "raw": str(getattr(child, "text", ""))[:300]}
                summary["via"] = via
                summaries[cname] = summary
                sdk_events.append({
                    "event": "handoff.dispatched" if via == "handoff" else "subagent.executed",
                    "handoff": "delegate_cluster_summary",
                    "cluster": cname,
                    "parent_run_id": turn_event["run_id"],
                    "child_run_id": getattr(child, "run_id", None),
                    "output": summary,
                })
            except (ProviderError, TurnTimeoutError, AgentOutputValidationError, Exception) as exc:
                sdk_events.append({"event": "subagent.bounded_error", "cluster": cname,
                                   "error": f"{type(exc).__name__}: {exc}"[:400]})
    finally:
        worker_subagent.run = original_run  # type: ignore[method-assign]
    sdk_turn_summary["parent_turns"] = len(turns)
    sdk_turn_summary["handoffs_dispatched"] = sum(1 for v in summaries.values() if v["via"] == "handoff")
    sdk_turn_summary["clusters_summarised"] = len(summaries)
    sdk_turn_summary["clusters_total"] = len(clusters)
    sdk_turn_summary["subagent_executed"] = bool(summaries)
    sdk_turn_summary["session_resumed"] = bool(resume and any(t["session_id"] == sid for t in turns))
    return summaries



def _run_gate_turn(
    *,
    gate_agent: Any,
    idx: int,
    task: dict[str, Any],
    sid: str,
    timeout_s: float,
    sink: dict[int, ConsensusResult],
    sdk_events: list[dict[str, Any]],
) -> ConsensusResult | None:
    """One gate Agent turn that must call quorum_consensus_call for planned claim ``idx``.

    Returns the consensus result the tool produced inside that turn, or None when the turn
    ended without it (the caller then runs the registry call directly and says so).
    """
    sink.pop(idx, None)
    message = (
        f"Gate claim {task['claim_id']} ({task['cluster_name']}): call quorum_consensus_call with "
        f"call_index={idx} and claim_id={task['claim_id']}."
    )
    try:
        turn = gate_agent.run(message, session_id=f"{sid}-gate", timeout_seconds=timeout_s)
    except Exception as exc:  # provider or tool failure inside the turn
        sdk_events.append({"event": "consensus.turn_error", "claim_id": task["claim_id"],
                           "error": f"{type(exc).__name__}: {str(exc)[:200]}"})
        return None
    run_id = getattr(turn, "run_id", None)
    sdk_events.append({
        "event": "session.turn",
        "agent": "quorum_gate",
        "claim_id": task["claim_id"],
        "run_id": run_id,
        "session_id": getattr(turn, "session_id", None),
        "thread_id": getattr(turn, "thread_id", None),
        "run_state": str(getattr(turn, "run_state", "")),
    })
    res = sink.get(idx)
    if res is None:
        return None
    sdk_events.append({
        "event": "tool.executed",
        "tool_name": "quorum_consensus_call",
        "scope": "READ_ONLY",
        "via": "agent_turn",
        "agent": "quorum_gate",
        "run_id": run_id,
        "call_id": f"{run_id}:quorum_consensus_call:{idx}",
        "claim_id": res.claim_id,
        "status": res.status,
        "score": res.agreement_score,
        "ok": True,
    })
    return res


def run_digest(
    *,
    repo: str = "openminion/openminion",
    out_dir: Path,
    adapter_config: AdapterConfig,
    approval_mode: ApprovalMode = "deny",
    min_claims: int = 10,
    stop_after: int | None = None,
    session_id: str | None = None,
    offline_issues: bool = False,
    run_sdk_turn: bool = True,
    config_path: Path | None = None,
    interactive_prompt: Callable[[str], str] | None = None,
    digest_approval: ApprovalMode = "allow_once",
    resume_session: bool = False,
) -> dict[str, Any]:
    """Execute the full Quorum OpenMinion 0.1.26 digest workflow.

    `digest_approval` is the operator decision for the PolicyCtl gate on the
    digest.md / digest.json / workbench.html writes: "deny" leaves them unwritten.
    `resume_session` makes each parent turn call `Agent.run(resume=True)` on the same session.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    sid = session_id or f"quorum-{uuid.uuid4().hex[:10]}"
    session_dir = out_dir / "sessions" / sid
    session_dir.mkdir(parents=True, exist_ok=True)
    run_jsonl = out_dir / "run.jsonl"

    # Clear run.jsonl only on a brand-new session run (not resume)
    if session_id is None and run_jsonl.exists():
        run_jsonl.unlink()

    # 1. Load prior digest memory via OpenMinion MemoryBundle
    memory_path = out_dir / "memory_bundle.json"
    prior_memory_note: str | None = None
    prior_claims: dict[str, str] = {}
    prior_session: str | None = None
    memory_events: list[dict[str, Any]] = []
    if memory_path.exists():
        prior_bundle = load_bundle(memory_path)
        import_summary = import_bundle(prior_bundle, trust_mode="direct")
        if prior_bundle.items:
            last_item = prior_bundle.items[-1]
            prior_session = str(last_item.get("session_id", "unknown"))
            prior_claims = {str(k): str(v) for k, v in (last_item.get("claims") or {}).items()}
            prior_memory_note = (
                f"Prior session `{prior_session}` checked "
                f"{last_item.get('total_claims', 0)} claims (bundle items={import_summary['item_count']})."
            )
        memory_events.append({
            "event": "memory.loaded",
            "bundle": memory_path.name,
            "item_count": import_summary["item_count"],
            "prior_session": prior_session,
            "prior_claim_statuses": len(prior_claims),
            "timestamp": _utc_now(),
        })

    # 2. Fetch & cluster issues (read-only), or restore exact session plan if resuming
    plan_path = session_dir / "plan.json"
    resumed_from_count = len(_load_existing_claims(run_jsonl)) if session_id is not None else 0
    snapshot_path = session_dir / "issues_snapshot.json"
    if session_id is not None and plan_path.exists():
        loaded_plan = json.loads(plan_path.read_text(encoding="utf-8"))
        repo = str(loaded_plan.get("repo") or repo)
        tasks = list(loaded_plan["tasks"])
        if snapshot_path.exists():
            # Resume re-reads the exact issues the plan was made from, not today's tracker.
            issues = issues_from_raw(json.loads(snapshot_path.read_text(encoding="utf-8")))
        else:
            issues, _ = fetch_issues(repo=repo, limit=30, offline=offline_issues)
        clusters = cluster_issues(issues)
    else:
        issues, issue_meta = fetch_issues_with_meta(repo=repo, limit=30, offline=offline_issues)
        snapshot_path.write_text(json.dumps(issue_meta.pop("raw_issues"), indent=2), encoding="utf-8")
        clusters = cluster_issues(issues)
        tasks = _build_claim_tasks(clusters, min_claims=min_claims)
        plan_path.write_text(
            json.dumps(
                {
                    "repo": repo,
                    "session_id": sid,
                    "issue_source": issue_meta["source"],
                    "issue_fetch": issue_meta,
                    "tasks": tasks,
                    "created_at": _utc_now(),
                },
                indent=2,
            ),
            encoding="utf-8",
        )

    # 3. Boot OpenMinion APIRuntime + Agent + Handoff subagent + PolicyCtl + ToolRegistry
    base_cfg = _resolve_config_path(config_path)
    runtime_cfg = _build_portable_runtime_config(
        base_config_path=base_cfg,
        adapter_config=adapter_config,
        runtime_dir=out_dir / ".openminion_runtime",
    )
    client = CortensorConsensusClient(adapter_config)
    approval_handler = _make_approval_handler(approval_mode, interactive_prompt)
    consensus_sink: dict[int, ConsensusResult] = {}
    prepared_digests: dict[str, str] = {}
    fetch_tool, quorum_tool, write_tool = build_quorum_tools(
        adapter_config=adapter_config,
        output_dir=out_dir,
        offline_issues=offline_issues,
        client=client,
        approval_callback=approval_handler,
        planned_calls={i: t for i, t in enumerate(tasks, start=1)},
        result_sink=consensus_sink,
        prepared_digests=prepared_digests,
    )

    sdk_events: list[dict[str, Any]] = []
    approval_records: list[dict[str, Any]] = []
    sdk_turn_summary: dict[str, Any] = {
        "apiruntime_booted": False,
        "subagent_delegated": False,
        "subagent_executed": False,
        "tools_executed_count": 0,
        "approval_gate_exercised": False,
        "gated_write_permitted": False,
        "tool_inventory_count": 0,
        "runtime_posture": {},
        "approval_records": approval_records,
    }
    cluster_summaries: dict[str, dict[str, Any]] = {}

    sdk_events.extend(memory_events)
    # OpenMinion's doctor probe guards the boot: a broken runtime config stops the run with its remediation.
    booted: dict[str, Any] = {}

    def _boot() -> dict[str, Any]:
        booted["runtime"] = APIRuntime.from_config_path(str(runtime_cfg), logging_mode="interactive")
        return {"tools": len(booted["runtime"].tool_inventory_report())}

    probe = probe_runtime_bootstrap(
        bootstrap_fn=_boot,
        success_message="Quorum APIRuntime booted",
        failure_remediation="Check the provider block in the generated runtime config.",
    )
    sdk_events.append({"event": "diagnostics.probe", "id": probe.id, "status": probe.status,
                       "message": probe.message, "details": probe.details, "timestamp": _utc_now()})
    if probe.status != "ok":
        (out_dir / "sdk_events.json").write_text(
            json.dumps({"summary": sdk_turn_summary, "events": sdk_events}, indent=2), encoding="utf-8")
        raise RuntimeError(f"{probe.message}. {probe.remediation}")
    runtime = booted["runtime"]
    try:
        sdk_events.append({"event": "apiruntime.booted", "timestamp": _utc_now()})
        sdk_turn_summary["apiruntime_booted"] = True
        sdk_turn_summary["tool_inventory_count"] = len(runtime.tool_inventory_report())
        posture = runtime.runtime_posture(agent_id="quorum")
        sdk_turn_summary["runtime_posture"] = {
            "runtime_mode": posture.get("runtime_mode"),
            "agent_id": "quorum",
        }

        parent_agent = Agent(
            agent_id="quorum",
            runtime=runtime,
            name="quorum_coordinator",
            session_id=sid,
            instructions=(
                "You coordinate weekly OpenMinion issue digests with Cortensor consensus."
            ),
            tools=[fetch_tool, quorum_tool, write_tool],
        )
        worker_subagent = subagent(
            parent_agent,
            name="cluster_worker",
            instructions=(
                "You are a structured synthesis subagent. Do not call external tools. "
                "Return ONLY a single raw JSON object (no markdown fences) matching "
                "IssueClusterSummary with keys: cluster_name (string), issue_numbers (list of ints), "
                "headline (string), key_theme (string), recommended_action (string)." + _think_off()
            ),
            output_type=IssueClusterSummary,
            timeout_seconds=int(max(60, adapter_config.timeout_s)),
        )
        cluster_handoff = Handoff(
            target=worker_subagent,
            name="delegate_cluster_summary",
            description="Delegate one issue cluster summary to a bounded read-only subagent.",
        )
        coordinator = Agent(
            agent_id="quorum",
            runtime=runtime,
            name="quorum_coordinator",
            session_id=sid,
            instructions=(
                "You coordinate weekly OpenMinion issue digests. For every cluster you are given, "
                "call delegate_cluster_summary exactly once. Pass only the `message` argument (the cluster text); "
            "omit the optional task_update argument. After the tool returns, reply with one plain line naming the "
            "cluster and its headline, written before any <finalization_status> trailer (the runtime strips the "
            "trailer, so a reply holding only the trailer arrives empty)."
                + _think_off()
            ),
            handoffs=[cluster_handoff],
            forced_tools=[cluster_handoff.resolved_name()],
        )
        sdk_turn_summary["subagent_delegated"] = True
        sdk_events.append({
            "event": "subagent.configured",
            "child_agent": worker_subagent.name,
            "handoff": cluster_handoff.resolved_name(),
            "coordinator": coordinator.name,
            "tool_allowlist": list(worker_subagent.subagent_context.tool_allowlist)
            if worker_subagent.subagent_context
            else [],
        })

        if run_sdk_turn and clusters:
            # One real parent turn per cluster; each dispatches the Handoff to cluster_worker.
            cluster_summaries = _run_cluster_handoffs(
                parent_agent=coordinator,
                worker_subagent=worker_subagent,
                clusters=clusters,
                sid=sid,
                timeout_s=max(60.0, adapter_config.timeout_s),
                resume=resume_session,
                sdk_events=sdk_events,
                sdk_turn_summary=sdk_turn_summary,
            )
            sdk_turn_summary["subagent_output"] = cluster_summaries
        else:
            sdk_turn_summary["session_resumed"] = False

        with runtime.tools.temporary_registration_scope(), ExitStack() as risk_scope:
            sdk_turn_summary["registered_tools"] = _register_tool_functions(
                runtime, [fetch_tool, quorum_tool, write_tool], risk_scope
            )
            read_ctx = ToolExecutionContext(
                channel="console",
                target="quorum",
                session_id=sid,
                tool_registry=runtime.tools,
            )

            # Execute READ_ONLY issue fetch via registered OpenMinion ToolRegistry
            fetch_batch = runtime.tools.execute_calls(
                [
                    ProviderToolCall(
                        id=f"call-fetch-{sid}",
                        name="fetch_openminion_issues",
                        arguments={"repo": repo, "limit": 30},
                    )
                ],
                context=read_ctx,
            )
            if fetch_batch.results and fetch_batch.results[0].ok:
                sdk_turn_summary["tools_executed_count"] += 1
                sdk_events.append({
                    "event": "tool.executed",
                    "tool_name": "fetch_openminion_issues",
                    "scope": "READ_ONLY",
                    "call_id": fetch_batch.results[0].call_id,
                    "ok": True,
                })

            # Execute consensus-gated calls 1..N through registered OpenMinion `quorum_consensus_call` tool
            gate_agent = Agent(
                agent_id="quorum",
                runtime=runtime,
                name="quorum_gate",
                session_id=f"{sid}-gate",
                instructions=(
                    "You gate weekly digest claims through Cortensor consensus. For each request, call "
                    "quorum_consensus_call exactly once with the call_index and claim_id you are given; "
                    "leave the other arguments out, the tool fills the planned prompt. After the tool "
                    "returns, reply with one plain line naming the claim status, written before any "
                    "<finalization_status> trailer (a reply holding only the trailer arrives empty)." + _think_off()
                ),
                tools=[quorum_tool],
                forced_tools=["quorum_consensus_call"],
            )
            gate_timeout_s = max(600.0, adapter_config.timeout_s * 4)
            sdk_turn_summary["consensus_calls_via_agent_turn"] = 0
            existing = _load_existing_claims(run_jsonl)
            done_indices = {r.call_index for r in existing}
            records: list[ConsensusResult] = list(existing)

            for idx, task in enumerate(tasks, start=1):
                if idx in done_indices:
                    continue
                if stop_after is not None and len(records) >= stop_after:
                    sdk_events.append({
                        "event": "session.paused_for_resume",
                        "completed_claims": len(records),
                        "total_planned": len(tasks),
                    })
                    break
                res = None
                if run_sdk_turn:
                    # The gate Agent's own turn calls the registered quorum_consensus_call tool.
                    res = _run_gate_turn(
                        gate_agent=gate_agent, idx=idx, task=task, sid=sid,
                        timeout_s=gate_timeout_s, sink=consensus_sink, sdk_events=sdk_events,
                    )
                    if res is not None:
                        sdk_turn_summary["tools_executed_count"] += 1
                        sdk_turn_summary["consensus_calls_via_agent_turn"] += 1
                if res is None:
                    if run_sdk_turn:
                        sdk_events.append({"event": "consensus.parent_direct", "claim_id": task["claim_id"],
                                           "reason": "gate turn ended without a quorum_consensus_call result"})
                    call_batch = runtime.tools.execute_calls(
                        [
                            ProviderToolCall(
                                id=f"call-quorum-{idx}",
                                name="quorum_consensus_call",
                                arguments={
                                    "call_index": idx,
                                    "claim_id": task["claim_id"],
                                    "cluster_name": task["cluster_name"],
                                    "prompt": task["prompt"],
                                    "issue_numbers_json": json.dumps(task["issue_numbers"]),
                                },
                            )
                        ],
                        context=read_ctx,
                    )
                    tool_res = call_batch.results[0]
                    if not tool_res.ok:
                        raise RuntimeError(f"quorum_consensus_call tool failed: {tool_res.error}")
                    sdk_turn_summary["tools_executed_count"] += 1
                    raw_tool_json = json.loads(str(tool_res.content))
                    if isinstance(raw_tool_json, dict) and "result" in raw_tool_json:
                        res = ConsensusResult.model_validate_json(str(raw_tool_json["result"]))
                    else:
                        res = ConsensusResult.model_validate(raw_tool_json)
                    sdk_events.append({
                        "event": "tool.executed",
                        "tool_name": "quorum_consensus_call",
                        "scope": "READ_ONLY",
                        "via": "registry_direct",
                        "call_id": tool_res.call_id,
                        "claim_id": res.claim_id,
                        "status": res.status,
                        "score": res.agreement_score,
                        "ok": True,
                    })
                _append_claim_record(run_jsonl, res)
                records.append(res)

            # Claim-summary step: an OpenMinion Agent(output_type=IssueClusterSummary) whose
            # gated write_issue_digest call is approved by PolicyCtl + consensus status.
            _run_claim_summary_step(
                runtime=runtime,
                records=records,
                out_dir=out_dir,
                sid=sid,
                read_ctx=read_ctx,
                run_sdk_turn=run_sdk_turn,
                timeout_s=max(60.0, adapter_config.timeout_s),
                sdk_events=sdk_events,
                sdk_turn_summary=sdk_turn_summary,
                approval_records=approval_records,
                prepared_digests=prepared_digests,
            )

            # One retry per cluster whose miner answers named nothing from its issues; every
            # retry (prompt, raw answer, model, request id) is written to action_retries.json.
            action_retries: list[dict[str, Any]] = []

            retry_counts: dict[str, int] = {}

            def _retry_action(cname: str, items: list[GitHubIssue], names: list[str]) -> tuple[str, str]:
                # Each retry of a cluster asks the next miner, so one model's habit does not repeat.
                retry_counts[cname] = retry_counts.get(cname, 0) + 1
                entry = client.retry_grounded_action(
                    cluster_name=cname,
                    issues=[(i.number, i.title, i.body) for i in items[:6]],
                    names=names,
                    timeout_s=max(60.0, adapter_config.timeout_s),
                    miner_slot=retry_counts[cname],
                )
                action_retries.append(entry)
                return entry.get("next_action", ""), entry.get("model", "")

            # Digest, JSON and workbench land on disk only through the gated write tool.
            dis_md, dis_json = _write_disagreement_artifacts(records=records, out_dir=out_dir)
            report, contents = _build_digest_report(
                repo=repo,
                session_id=sid,
                records=records,
                out_dir=out_dir,
                prior_memory_note=prior_memory_note,
                prior_claims=prior_claims,
                prior_session=prior_session,
                cluster_summaries=cluster_summaries,
                clusters=clusters,
                action_retry=lambda cname, items, names: _retry_action(cname, items, names),
            )
            if action_retries:
                contents["action_retries.json"] = json.dumps(action_retries, indent=2)
            digest_written: dict[str, bool] = {}
            for fname, body in contents.items():
                digest_written[fname] = _gated_write(
                    runtime,
                    sid=sid,
                    out_dir=out_dir,
                    filename=fname,
                    content=body,
                    allow=digest_approval == "allow_once",
                    sdk_events=sdk_events,
                    approval_records=approval_records,
                )
            sdk_turn_summary["digest_written"] = digest_written

        # Save OpenMinion MemoryBundle for next week's recall
        existing_items: list[dict[str, Any]] = []
        if memory_path.exists():
            existing_items = list(load_bundle(memory_path).items)
        existing_items.append({
            "session_id": sid,
            "repo": repo,
            "timestamp": _utc_now(),
            "total_claims": len(records),
            "verified": sum(1 for r in records if r.status == "VERIFIED"),
            "unverified": sum(1 for r in records if r.status == "UNVERIFIED"),
            "fallback": sum(1 for r in records if r.status == "FALLBACK"),
            "overridden": sum(1 for r in records if r.status == "OVERRIDDEN"),
            "claims": {r.claim_id: r.status for r in records},
        })
        bundle = export_bundle(
            existing_items[-10:],
            metadata={"app": "quorum", "openminion_version": "0.1.26"},
        )
        save_bundle(bundle, memory_path)
        sdk_events.append({
            "event": "memory.saved",
            "bundle": memory_path.name,
            "item_count": len(bundle.items),
            "claim_statuses": len(records),
            "timestamp": _utc_now(),
        })
    finally:
        runtime.close()

    (out_dir / "sdk_events.json").write_text(
        json.dumps({"summary": sdk_turn_summary, "events": sdk_events}, indent=2),
        encoding="utf-8",
    )
    return {
        "session_id": sid,
        "status": "paused" if (stop_after is not None and len(records) < len(tasks)) else "completed",
        "completed_claims": len(records),
        "total_planned": len(tasks),
        "run_jsonl": str(run_jsonl),
        "digest_md": report.markdown_path,
        "workbench_html": report.workbench_path,
        "disagreement_md": str(dis_md),
        "disagreement_json": str(dis_json),
        "memory_bundle": str(memory_path),
        "used_standin": report.used_standin,
        "digest_written": digest_written,
        "sdk_summary": sdk_turn_summary,
    }


def resume_digest(
    *,
    session_id: str,
    out_dir: Path,
    adapter_config: AdapterConfig,
    approval_mode: ApprovalMode = "deny",
    offline_issues: bool = False,
    run_sdk_turn: bool = False,
    digest_approval: ApprovalMode = "allow_once",
) -> dict[str, Any]:
    """Resume an interrupted Quorum session via APIRuntime + MemoryBundle + ToolRegistry without duplicating claims (T5)."""
    plan_path = out_dir / "sessions" / session_id / "plan.json"
    if not plan_path.exists():
        raise FileNotFoundError(f"No session plan found at {plan_path}")
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    run_jsonl = out_dir / "run.jsonl"
    existing_count = len(_load_existing_claims(run_jsonl))

    res = run_digest(
        repo=str(plan.get("repo") or "openminion/openminion"),
        out_dir=out_dir,
        adapter_config=adapter_config,
        approval_mode=approval_mode,
        session_id=session_id,
        offline_issues=offline_issues,
        run_sdk_turn=run_sdk_turn,
        digest_approval=digest_approval,
        resume_session=True,
    )
    final_records = _load_existing_claims(run_jsonl)
    return {
        **res,
        "status": "resumed_completed",
        "resumed_from_count": existing_count,
        "completed_claims": len(final_records),
        "unique_claims": len({r.call_index for r in final_records}),
        "plan_restored": True,
        # True only when a parent turn really ran with Agent.run(resume=True) on this session id.
        "sdk_session_restored": bool(res["sdk_summary"].get("session_resumed")),
    }


def replay_call(run_jsonl: Path, *, call_index: int) -> ConsensusResult:
    """Reproduce a single stored call deterministically with zero network (T6)."""
    records = _load_existing_claims(run_jsonl)
    for r in records:
        if r.call_index == call_index:
            return replay_consensus_record(r.model_dump())
    raise KeyError(f"Call {call_index} not found in {run_jsonl}")
