"""OpenMinion @tool definitions for Quorum (READ_ONLY vs WRITE_SAFE+dangerous)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from openminion import tool

from quorum.cortensor_adapter import AdapterConfig, CortensorConsensusClient
from quorum.github_issues import cluster_issues, fetch_issues


def build_quorum_tools(
    *,
    adapter_config: AdapterConfig,
    output_dir: Path,
    offline_issues: bool = False,
    client: CortensorConsensusClient | None = None,
    approval_callback: Any | None = None,
):
    """Build OpenMinion @tool functions bound to this Quorum session."""

    active_client = client or CortensorConsensusClient(adapter_config)

    @tool(min_scope="READ_ONLY", idempotent=True)
    def fetch_openminion_issues(repo: str = "openminion/openminion", limit: int = 30) -> str:
        """Fetch public open GitHub issues (read-only) and return clustered JSON."""
        issues, source = fetch_issues(repo=repo, limit=limit, offline=offline_issues)
        clusters = cluster_issues(issues)
        payload = {
            "repo": repo,
            "source": source,
            "total_issues": len(issues),
            "clusters": {
                name: [
                    {"number": i.number, "title": i.title, "url": i.url}
                    for i in items
                ]
                for name, items in clusters.items()
            },
        }
        return json.dumps(payload, ensure_ascii=True)

    @tool(min_scope="READ_ONLY", idempotent=True)
    def quorum_consensus_call(
        call_index: int,
        claim_id: str,
        cluster_name: str,
        prompt: str,
        issue_numbers_json: str = "[]",
    ) -> str:
        """Run a prompt across N Cortensor miners (/delegate + /validate) or local stand-in."""
        try:
            parsed_nums = [int(x) for x in json.loads(issue_numbers_json)]
        except Exception:
            parsed_nums = []
        result = active_client.run_consensus_call(
            call_index=call_index,
            claim_id=claim_id,
            cluster_name=cluster_name,
            issue_numbers=parsed_nums,
            prompt=prompt,
            approval_callback=approval_callback,
        )
        return result.model_dump_json()

    @tool(min_scope="WRITE_SAFE", dangerous=True)
    def write_issue_digest(filename: str, content: str) -> str:
        """Write verified digest output to disk. Gated by OpenMinion approval policy."""
        output_dir.mkdir(parents=True, exist_ok=True)
        safe_name = Path(filename).name
        target = output_dir / safe_name
        target.write_text(content, encoding="utf-8")
        return json.dumps({"written": str(target), "bytes": len(content.encode("utf-8"))})

    return fetch_openminion_issues, quorum_consensus_call, write_issue_digest
