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
    planned_calls: dict[int, dict[str, Any]] | None = None,
    result_sink: dict[int, Any] | None = None,
    prepared_digests: dict[str, str] | None = None,
):
    """Build OpenMinion @tool functions bound to this Quorum session.

    ``planned_calls`` maps call_index to the planned task (claim_id, cluster_name, prompt,
    issue_numbers). When an Agent turn calls ``quorum_consensus_call`` the planned prompt and
    issues win over the model's arguments, so the coordinator model picks which claim to gate
    but cannot rewrite what the miners are asked. ``result_sink`` receives each result.
    ``prepared_digests`` maps a digest filename to the text the gate built from the verified rows;
    ``write_issue_digest`` writes it when the agent names that file and leaves ``content`` empty.
    """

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
        cluster_name: str = "",
        prompt: str = "",
        issue_numbers_json: str = "[]",
    ) -> str:
        """Run a planned claim's prompt across N Cortensor miners (/delegate + /validate) or local stand-in."""
        planned = (planned_calls or {}).get(int(call_index))
        if planned_calls is not None and planned is None:
            raise ValueError(f"call_index {call_index} is not a planned claim")
        if planned is not None:
            if claim_id and claim_id != str(planned["claim_id"]):
                raise ValueError(f"claim_id {claim_id} does not match planned call {call_index}")
            claim_id = str(planned["claim_id"])
            cluster_name = str(planned["cluster_name"])
            prompt = str(planned["prompt"])
            parsed_nums = [int(x) for x in planned["issue_numbers"]]
        else:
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
        if result_sink is not None:
            result_sink[int(call_index)] = result
        return result.model_dump_json()

    @tool(min_scope="WRITE_SAFE", dangerous=True)
    def write_issue_digest(filename: str, content: str = "") -> str:
        """Write verified digest output to disk. Leave content empty to write the digest the gate prepared
        from the verified rows for this filename. Gated by OpenMinion approval policy."""
        output_dir.mkdir(parents=True, exist_ok=True)
        safe_name = Path(filename).name
        source = "argument"
        if not content and prepared_digests and safe_name in prepared_digests:
            content, source = prepared_digests[safe_name], "prepared_from_verified_rows"
        target = output_dir / safe_name
        target.write_text(content, encoding="utf-8")
        return json.dumps({"written": str(target), "bytes": len(content.encode("utf-8")), "content_source": source})

    return fetch_openminion_issues, quorum_consensus_call, write_issue_digest
