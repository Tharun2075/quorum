"""Read-only GitHub issue fetcher and deterministic area clusterer."""

from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass
from pathlib import Path
from datetime import datetime, timezone
from typing import Any

from quorum.consensus import ISSUE_BODY_CAP

_FIXTURE_PATH = Path(__file__).resolve().parent / "fixtures" / "openminion_issues.json"


@dataclass(frozen=True)
class GitHubIssue:
    number: int
    title: str
    body: str
    labels: tuple[str, ...]
    created_at: str
    url: str


GH_ISSUE_FIELDS = "number,title,body,labels,createdAt,url"


class LiveIssueFetchError(RuntimeError):
    """Live issues were asked for and GitHub could not serve them; never replaced by the snapshot silently."""


def gh_issue_query(repo: str, limit: int) -> list[str]:
    return ["gh", "issue", "list", "--repo", repo, "--state", "open", "--limit", str(limit), "--json", GH_ISSUE_FIELDS]


def fetch_issues_with_meta(
    repo: str = "openminion/openminion",
    *,
    limit: int = 30,
    offline: bool = False,
) -> tuple[list[GitHubIssue], dict[str, Any]]:
    """Read-only fetch. Live: `gh issue list` (GitHub REST API) -> source=github_api with the query,
    fetch time and pinned issue numbers. Offline: the bundled snapshot -> source=fixture.
    A failed live fetch raises LiveIssueFetchError instead of falling back to the snapshot."""
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    if offline:
        raw_items = json.loads(_FIXTURE_PATH.read_text(encoding="utf-8"))[:limit] if _FIXTURE_PATH.exists() else []
        issues = _parse_issues(raw_items)
        meta = {"source": "fixture", "fixture": _FIXTURE_PATH.name, "repo": repo}
    else:
        query = gh_issue_query(repo, limit)
        try:
            proc = subprocess.run(query, capture_output=True, text=True, timeout=30, check=True)
            raw_items = json.loads(proc.stdout)
        except (OSError, subprocess.SubprocessError, ValueError) as exc:
            raise LiveIssueFetchError(
                f"live GitHub issue fetch failed ({type(exc).__name__}); "
                "check `gh auth status` or rerun with --offline-issues to use the bundled snapshot"
            ) from exc
        issues = _parse_issues(raw_items)
        meta = {"source": "github_api", "repo": repo, "query": " ".join(query), "fetched_at": fetched_at}
    meta["issue_count"] = len(issues)
    meta["issue_numbers"] = sorted(i.number for i in issues)
    meta["raw_issues"] = raw_items
    return issues, meta


def fetch_issues(
    repo: str = "openminion/openminion",
    *,
    limit: int = 30,
    offline: bool = False,
) -> tuple[list[GitHubIssue], str]:
    """Fetch public open issues read-only; returns (issues, "github_api:<repo>" or "fixture:<file>")."""
    issues, meta = fetch_issues_with_meta(repo, limit=limit, offline=offline)
    label = meta["repo"] if meta["source"] == "github_api" else meta["fixture"]
    return issues, f"{meta['source']}:{label}"


def issues_from_raw(raw_items: list[dict[str, Any]]) -> list[GitHubIssue]:
    return _parse_issues(raw_items)


def _parse_issues(raw_items: list[dict[str, Any]]) -> list[GitHubIssue]:
    issues: list[GitHubIssue] = []
    for item in raw_items:
        labels = tuple(
            str(lbl.get("name", "")).strip()
            for lbl in (item.get("labels") or [])
            if isinstance(lbl, dict) and str(lbl.get("name", "")).strip()
        )
        issues.append(
            GitHubIssue(
                number=int(item.get("number", 0)),
                title=str(item.get("title", "")).strip(),
                body=str(item.get("body", "") or "")[:ISSUE_BODY_CAP].strip(),
                labels=labels,
                created_at=str(item.get("createdAt", "")),
                url=str(item.get("url", "")),
            )
        )
    return issues


_CLUSTER_ORDER = (
    "providers_and_llm",
    "cli_and_doctor",
    "config_and_storage",
    "tools_and_security",
    "memory_and_runtime",
    "ci_and_release",
    "docs_and_dx",
)

# Conventional title prefixes ("cli: ...", "bug(llm): ...") are the author's own
# area call, so they outrank labels and keywords.
_TITLE_PREFIX = {
    "llm": "providers_and_llm",
    "provider": "providers_and_llm",
    "providers": "providers_and_llm",
    "cli": "cli_and_doctor",
    "config": "config_and_storage",
    "storage": "config_and_storage",
    "tool": "tools_and_security",
    "tools": "tools_and_security",
    "security": "tools_and_security",
    "memory": "memory_and_runtime",
    "brain": "memory_and_runtime",
    "runtime": "memory_and_runtime",
    "daemon": "memory_and_runtime",
    "a2a": "memory_and_runtime",
    "ci": "ci_and_release",
    "release": "ci_and_release",
    "docs": "docs_and_dx",
}

_LABEL_CLUSTER = {
    "area:providers": "providers_and_llm",
    "area:cli": "cli_and_doctor",
    "area:config": "config_and_storage",
    "area:storage": "config_and_storage",
    "area:tools": "tools_and_security",
    "area:approvals": "tools_and_security",
    "area:security": "tools_and_security",
    "area:memory": "memory_and_runtime",
    "area:sessions": "memory_and_runtime",
    "area:runtime": "memory_and_runtime",
    "area:brain": "memory_and_runtime",
    "github_actions": "ci_and_release",
    "area:ci": "ci_and_release",
    "documentation": "docs_and_dx",
}

_KEYWORDS = {
    "providers_and_llm": ("provider", "llm", "temperature", "proxy", "openrouter", "prompt", "retried", "decode"),
    "cli_and_doctor": ("doctor", "openminion agent list", "storage verify", "models view", "exits 1", "--json"),
    "config_and_storage": ("config", "bom", "utf-8", "agents.", "sqlite", "migrate"),
    "tools_and_security": ("@tool", "forced_tools", "min_scope", "dangerous", "allowlist", "approval"),
    "memory_and_runtime": ("memory", "session", "resume", "thread", "daemon", "serve", "runtime home", "a2a"),
    "ci_and_release": ("pypi", "release", "packaging", "dispatch", "workflow", "clean clone", "clean checkout", "ci ", "test_", "tests on a clean"),
    "docs_and_dx": ("docs", "documentation", "readme", ".md", "example"),
}


def _title_prefix(title: str) -> str | None:
    head = title.split(":", 1)[0].strip().lower() if ":" in title else ""
    head = head.removeprefix("bug(").removeprefix("feat(").rstrip(")")
    return _TITLE_PREFIX.get(head)


def classify_issue(issue: GitHubIssue) -> str:
    """Pick one cluster from title prefix, area labels, title and body keywords."""
    scores = dict.fromkeys(_CLUSTER_ORDER, 0.0)
    prefix = _title_prefix(issue.title)
    if prefix:
        scores[prefix] += 6.0
    for label in issue.labels:
        hit = _LABEL_CLUSTER.get(label.lower())
        if hit:
            # Docs labels are added to many non-docs bugs; count them lightly.
            scores[hit] += 1.0 if hit == "docs_and_dx" else 3.0
    title = issue.title.lower()
    body = issue.body.lower()
    for name, words in _KEYWORDS.items():
        scores[name] += 2.0 * sum(1 for w in words if w in title)
        scores[name] += 0.5 * min(2, sum(1 for w in words if w in body))
    best = max(_CLUSTER_ORDER, key=lambda name: (scores[name], -_CLUSTER_ORDER.index(name)))
    return best if scores[best] > 0 else "docs_and_dx"


def cluster_issues(issues: list[GitHubIssue]) -> dict[str, list[GitHubIssue]]:
    """Group open issues into deterministic OpenMinion SDK clusters."""
    clusters: dict[str, list[GitHubIssue]] = {name: [] for name in _CLUSTER_ORDER}
    for issue in issues:
        clusters[classify_issue(issue)].append(issue)
    return {k: v for k, v in clusters.items() if v}
