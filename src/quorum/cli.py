"""Typer CLI entrypoint for Quorum."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table

from quorum.agent import replay_call, resume_digest, run_digest
from quorum.cortensor_adapter import AdapterConfig, CortensorConsensusClient, append_probe_history
from quorum.models import ConsensusResult
from quorum.workbench import render_workbench_html

app = typer.Typer(
    name="quorum",
    help="Quorum: consensus-gated OpenMinion 0.1 agent on Cortensor.",
    add_completion=False,
)
console = Console()


@app.command()
def digest(
    repo: str = typer.Option("openminion/openminion", help="Public GitHub repository to summarize."),
    miners: int = typer.Option(3, min=1, max=9, help="Number of miner votes per claim."),
    router_url: Optional[str] = typer.Option(None, help="Cortensor router base URL."),
    local_url: Optional[str] = typer.Option(None, help="Local OpenAI-compatible stand-in URL."),
    local_model: Optional[str] = typer.Option(None, help="Local stand-in model identifier."),
    local_miners: Optional[str] = typer.Option(
        None,
        help="Multi-model local miner spec (`url|model|label;...` or JSON list).",
    ),
    out_dir: Path = typer.Option(Path("evidence"), help="Output directory for evidence & digest."),
    inject_split_call: Optional[int] = typer.Option(None, help="Inject a miner split fault at call index."),
    force_timeout_call: Optional[int] = typer.Option(None, help="Force a TurnTimeoutError at call index."),
    approval_mode: str = typer.Option("deny", help="Split-vote approval mode: deny | allow_once | interactive."),
    timeout_s: float = typer.Option(25.0, help="Per-call timeout in seconds."),
    min_claims: int = typer.Option(10, min=1, help="Minimum claims in the digest."),
    stop_after: Optional[int] = typer.Option(None, help="Stop cleanly after N claims for resume testing."),
    offline_issues: bool = typer.Option(False, help="Use bundled real issue snapshot instead of gh CLI."),
    skip_sdk_turn: bool = typer.Option(False, help="Skip initial OpenMinion Agent turn (for fast fault tests)."),
    digest_approval: str = typer.Option(
        "allow_once", help="PolicyCtl decision for the digest/workbench writes: allow_once | deny."
    ),
    backend: Optional[str] = typer.Option(
        None, help="Miner backend: router | portal | local (default: QUORUM_BACKEND or router)."
    ),
) -> None:
    """Run a consensus-gated issue digest using OpenMinion + Cortensor (/delegate + /validate)."""
    cfg = AdapterConfig.from_env(
        router_url=router_url,
        miners=miners,
        timeout_s=timeout_s,
        inject_split_call=inject_split_call,
        force_timeout_call=force_timeout_call,
        local_base_url=local_url,
        local_model=local_model,
        local_miners_spec=local_miners,
        backend=backend,
    )
    if cfg.backend == "portal":
        cfg.portal_log_path = str(out_dir / "portal_calls.jsonl")
    mode = approval_mode if approval_mode in {"interactive", "allow_once", "deny"} else "deny"
    result = run_digest(
        repo=repo,
        out_dir=out_dir,
        adapter_config=cfg,
        approval_mode=mode,  # type: ignore[arg-type]
        min_claims=min_claims,
        stop_after=stop_after,
        offline_issues=offline_issues,
        run_sdk_turn=not skip_sdk_turn,
        interactive_prompt=input if mode == "interactive" else None,
        digest_approval="deny" if digest_approval == "deny" else "allow_once",
    )
    console.print_json(json.dumps(result, indent=2))


@app.command()
def resume(
    session_id: str = typer.Argument(..., help="Session ID to resume."),
    out_dir: Path = typer.Option(Path("evidence"), help="Directory containing run.jsonl & sessions/."),
    router_url: Optional[str] = typer.Option(None, help="Cortensor router base URL."),
    miners: int = typer.Option(3, min=1, max=9, help="Number of miner votes per claim."),
    approval_mode: str = typer.Option("deny", help="Split-vote approval mode: deny | allow_once."),
    timeout_s: float = typer.Option(25.0, help="Per-call timeout in seconds."),
    offline_issues: bool = typer.Option(False, help="Use bundled issue snapshot."),
    sdk_turn: bool = typer.Option(
        False, help="Run the parent Agent turns again with Agent.run(resume=True) on this session."
    ),
    digest_approval: str = typer.Option(
        "allow_once", help="PolicyCtl decision for the digest/workbench writes: allow_once | deny."
    ),
) -> None:
    """Resume an interrupted Quorum session without repeating completed claims."""
    cfg = AdapterConfig.from_env(router_url=router_url, miners=miners, timeout_s=timeout_s)
    mode = "allow_once" if approval_mode == "allow_once" else "deny"
    result = resume_digest(
        session_id=session_id,
        out_dir=out_dir,
        adapter_config=cfg,
        approval_mode=mode,  # type: ignore[arg-type]
        offline_issues=offline_issues,
        run_sdk_turn=sdk_turn,
        digest_approval="deny" if digest_approval == "deny" else "allow_once",
    )
    console.print_json(json.dumps(result, indent=2))


@app.command()
def replay(
    run_jsonl: Path = typer.Argument(..., help="Path to evidence/run.jsonl."),
    call: int = typer.Option(..., "--call", min=1, help="1-based call index to replay offline."),
    compact: bool = typer.Option(False, "--compact", help="Narrow view: model and output only, cut at a word."),
) -> None:
    """Reproduce a stored call offline with zero network calls."""
    rec = replay_call(run_jsonl, call_index=call)
    table = Table(title=f"Quorum Replay — Call #{rec.call_index} ({rec.claim_id})")
    if compact:
        table.add_column("Model", no_wrap=True)
        table.add_column("Output")
        for m in rec.miners:
            words = m.output.split()[:4]
            table.add_row(m.model.rsplit("/", 1)[-1], " ".join(words))
    else:
        table.add_column("Miner", no_wrap=True)
        table.add_column("Model", no_wrap=True)
        table.add_column("Source", no_wrap=True)
        table.add_column("Request ID", no_wrap=True)
        table.add_column("Output", no_wrap=True)
        for m in rec.miners:
            table.add_row(m.miner_id, m.model, m.source, m.request_id, m.output[:54])
    console.print(table)
    console.print(
        f"Status: [bold]{rec.status}[/bold] | Score: {rec.agreement_score:.2f} | "
        f"Retried: {rec.retried} | Approval: {rec.approval_decision}"
    )


@app.command()
def probe(
    router_url: Optional[str] = typer.Option(None, help="Cortensor router base URL."),
    local_url: Optional[str] = typer.Option(None, help="Local OpenAI-compatible stand-in URL."),
    local_miners: Optional[str] = typer.Option(None, help="Multi-model local miner spec."),
    log: Optional[Path] = typer.Option(None, help="Optional JSONL path to append probe snapshot."),
) -> None:
    """Probe Cortensor router (/mcp, /delegate, /validate), Portal health, and local stand-in."""
    cfg = AdapterConfig.from_env(
        router_url=router_url,
        local_base_url=local_url,
        local_miners_spec=local_miners,
    )
    client = CortensorConsensusClient(cfg)
    report = client.probe_endpoints()
    if log is not None:
        append_probe_history(report, log)
    console.print_json(json.dumps(report, indent=2))


@app.command("export-workbench")
def export_workbench(
    run_jsonl: Path = typer.Argument(..., help="Path to evidence/run.jsonl."),
    digest_json: Path = typer.Option(Path("evidence/digest.json"), help="Path to digest.json."),
    out: Path = typer.Option(Path("evidence/workbench.html"), "--out", help="Output HTML path."),
) -> None:
    """Export the single-file HTML workbench from existing run artifacts."""
    from quorum.models import IssueDigestReport

    records = [
        ConsensusResult.model_validate_json(line)
        for line in run_jsonl.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    report = IssueDigestReport.model_validate_json(digest_json.read_text(encoding="utf-8"))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render_workbench_html(report=report, records=records), encoding="utf-8")
    console.print(f"Wrote workbench to {out}")


def main() -> None:
    app()


if __name__ == "__main__":
    main()
