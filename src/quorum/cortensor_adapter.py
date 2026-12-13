"""Cortensor /delegate + /validate adapter with local open-model stand-ins."""

from __future__ import annotations

import json
import os
import threading
import time
import uuid
from dataclasses import dataclass, field
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable
from urllib.parse import urlparse

import httpx
from openminion import ProviderError, TurnTimeoutError

from quorum.consensus import (
    DECISION_INSTRUCTION,
    DECISION_LABELS,
    issue_body_text,
    normalize_text,
    parse_decision,
    score_miner_votes,
)
from quorum.models import ConsensusResult, MinerVote


_DEFAULT_DISCOVERY_PORTS: tuple[tuple[str, str], ...] = (
    ("http://127.0.0.1:8082/v1", "mlx-8082"),
    ("http://127.0.0.1:8091/v1", "mlx-8091"),
    ("http://127.0.0.1:8092/v1", "mlx-8092"),
)


def canonical_model_name(raw_model: str, label: str | None = None) -> str:
    """Normalize local snapshot or filesystem paths into readable model names."""
    text = (raw_model or "").strip()
    if not text:
        return label or "unknown-model"
    # Convert /.../models--org--repo/snapshots/<sha> -> org/repo
    if "models--" in text:
        for part in Path(text).parts:
            if part.startswith("models--"):
                return part[len("models--") :].replace("--", "/", 1)
    if text.startswith("/"):
        return Path(text).name or text
    return text


def parse_local_miners_spec(raw: str, *, default_api_key: str = "local-mlx") -> list[dict[str, str]]:
    """Parse QUORUM_LOCAL_MINERS from JSON list or `url|model|label;...` string."""
    spec = raw.strip()
    if not spec:
        return []
    if spec.startswith("["):
        loaded = json.loads(spec)
        if not isinstance(loaded, list):
            raise ValueError("QUORUM_LOCAL_MINERS JSON must be a list")
        miners: list[dict[str, str]] = []
        for idx, item in enumerate(loaded, start=1):
            if not isinstance(item, dict):
                continue
            url = str(item.get("base_url") or "").strip().rstrip("/")
            model = str(item.get("model") or "").strip()
            if not url or not model:
                continue
            miners.append({
                "base_url": url,
                "model": model,
                "display_model": str(item.get("display_model") or canonical_model_name(model)),
                "label": str(item.get("label") or f"m{idx}"),
                "api_key": str(item.get("api_key") or default_api_key),
            })
        return miners

    miners = []
    for idx, chunk in enumerate(spec.split(";"), start=1):
        part = chunk.strip()
        if not part:
            continue
        fields = [f.strip() for f in part.split("|")]
        if len(fields) < 2 or not fields[0] or not fields[1]:
            continue
        miners.append({
            "base_url": fields[0].rstrip("/"),
            "model": fields[1],
            "display_model": canonical_model_name(fields[1]),
            "label": fields[2] if len(fields) >= 3 and fields[2] else f"m{idx}",
            "api_key": default_api_key,
        })
    return miners


PORTAL_DEFAULT_MODELS = ("oss-20b", "qwen", "gemma4")
# A Portal model that times out this many calls in a row is skipped (slot goes straight to FALLBACK).
PORTAL_BREAKER_TIMEOUTS = 2
PORTAL_MAX_TOKENS = 1200
DECISION_SYSTEM_PROMPT = (
    "You are an exact technical issue triager. Do not speculate. " + DECISION_INSTRUCTION
)


@dataclass
class AdapterConfig:
    """Runtime configuration for Quorum's Cortensor + stand-in adapter."""

    router_url: str = "https://router1-t0.cortensor.app"
    cortensor_api_key: str = ""
    cortensor_session_id: int = 0
    local_base_url: str = "http://127.0.0.1:8082/v1"
    local_model: str = "auto"
    local_api_key: str = "local-mlx"
    local_miners: list[dict[str, str]] = field(default_factory=list)
    local_overridden: bool = False
    miners: int = 3
    threshold: float = 0.67
    timeout_s: float = 25.0
    inject_split_call: int | None = None
    force_timeout_call: int | None = None
    prefer_cortensor: bool = True
    # backend: "router" (/delegate+/validate), "portal" (api.cortensor.app chat completions) or "local".
    backend: str = "router"
    portal_base_url: str = "https://api.cortensor.app/v1"
    portal_api_key: str = ""
    portal_models: list[str] = field(default_factory=lambda: list(PORTAL_DEFAULT_MODELS))
    portal_timeout_s: float = 90.0
    portal_log_path: str | None = None

    @classmethod
    def from_env(
        cls,
        *,
        router_url: str | None = None,
        miners: int = 3,
        threshold: float = 0.67,
        timeout_s: float = 25.0,
        inject_split_call: int | None = None,
        force_timeout_call: int | None = None,
        local_base_url: str | None = None,
        local_model: str | None = None,
        local_miners_spec: str | None = None,
        backend: str | None = None,
    ) -> "AdapterConfig":
        raw_sid = os.environ.get("CORTENSOR_SESSION_ID", "").strip()
        try:
            sid = int(raw_sid) if raw_sid else 0
        except ValueError:
            sid = 0
        api_key = os.environ.get("QUORUM_LOCAL_API_KEY", "").strip() or "local-mlx"
        env_url = os.environ.get("QUORUM_LOCAL_BASE_URL", "").strip()
        env_model = os.environ.get("QUORUM_LOCAL_MODEL", "").strip()
        overridden = bool(local_base_url or local_model or env_url or env_model)
        miners_raw = (
            local_miners_spec
            if local_miners_spec is not None
            else os.environ.get("QUORUM_LOCAL_MINERS", "").strip()
        )
        parsed_miners = parse_local_miners_spec(miners_raw, default_api_key=api_key) if miners_raw else []
        chosen_backend = (backend or os.environ.get("QUORUM_BACKEND", "").strip() or "router").lower()
        if chosen_backend not in {"router", "portal", "local"}:
            raise ValueError(f"Unknown backend {chosen_backend!r}; use router, portal or local")
        raw_models = os.environ.get("CORTENSOR_PORTAL_MODELS", "").strip()
        portal_models = [m.strip() for m in raw_models.split(",") if m.strip()] or list(PORTAL_DEFAULT_MODELS)
        try:
            portal_timeout = float(os.environ.get("CORTENSOR_PORTAL_TIMEOUT_S", "").strip() or 90.0)
        except ValueError:
            portal_timeout = 90.0
        return cls(
            router_url=(
                router_url
                or os.environ.get("CORTENSOR_ROUTER_URL", "").strip()
                or "https://router1-t0.cortensor.app"
            ).rstrip("/"),
            cortensor_api_key=os.environ.get("CORTENSOR_API_KEY", "").strip(),
            cortensor_session_id=sid,
            local_base_url=(
                local_base_url
                or env_url
                or "http://127.0.0.1:8082/v1"
            ).rstrip("/"),
            local_model=(
                local_model
                or env_model
                or "auto"
            ),
            local_api_key=api_key,
            local_miners=parsed_miners,
            local_overridden=overridden,
            miners=max(1, miners),
            threshold=threshold,
            timeout_s=max(0.2, timeout_s),
            inject_split_call=inject_split_call,
            force_timeout_call=force_timeout_call,
            prefer_cortensor=chosen_backend != "local",
            backend=chosen_backend,
            portal_base_url=(
                os.environ.get("CORTENSOR_PORTAL_URL", "").strip() or "https://api.cortensor.app/v1"
            ).rstrip("/"),
            portal_api_key=os.environ.get("CORTENSOR_PORTAL_API_KEY", "").strip(),
            portal_models=portal_models,
            portal_timeout_s=max(0.2, portal_timeout),
        )


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _safe_url(url: str) -> str:
    parsed = urlparse(url)
    host = parsed.netloc.rsplit("@", 1)[-1]  # never keep user:password@
    return f"{parsed.scheme}://{host}{parsed.path}"


class CortensorConsensusClient:
    """Executes model calls via Cortensor /delegate + /validate, or falls back cleanly."""

    def __init__(self, config: AdapterConfig) -> None:
        self.config = config
        self._resolved_local_miners: list[dict[str, str]] | None = None
        self._portal_timeouts: dict[str, int] = {}
        self._portal_lock = threading.Lock()

    @staticmethod
    def _pick_model_from_v1_models(body: dict[str, Any], preferred_url: str) -> str | None:
        items = body.get("data") or []
        if not isinstance(items, list) or not items:
            return None
        ids = [str(x.get("id")) for x in items if isinstance(x, dict) and x.get("id")]
        # Prefer explicit local snapshot paths emitted at the tail of mlx_lm / mlx_vlm /v1/models
        for mid in reversed(ids):
            if mid.startswith("/"):
                return mid
        return ids[0] if ids else None

    def resolve_local_miners(self) -> list[dict[str, str]]:
        """Resolve per-miner local endpoints: explicit list first, else multi-port auto-discovery."""
        if self._resolved_local_miners is not None:
            return self._resolved_local_miners

        if self.config.local_miners:
            self._resolved_local_miners = list(self.config.local_miners)
            return self._resolved_local_miners

        primary_model = self.config.local_model
        if primary_model == "auto":
            try:
                with httpx.Client(timeout=0.45) as client:
                    mr = client.get(f"{self.config.local_base_url}/models")
                    if mr.status_code == 200:
                        picked = self._pick_model_from_v1_models(mr.json(), self.config.local_base_url)
                        if picked:
                            primary_model = picked
            except Exception:
                pass
            if primary_model == "auto":
                primary_model = "mlx-community/Qwen2.5-VL-7B-Instruct-8bit"

        primary = {
            "base_url": self.config.local_base_url,
            "model": primary_model,
            "display_model": canonical_model_name(primary_model),
            "label": "m1",
            "api_key": self.config.local_api_key,
        }
        # Only probe sibling default MLX ports when caller kept the default primary loopback URL.
        if self.config.local_overridden or self.config.local_base_url != "http://127.0.0.1:8082/v1":
            self._resolved_local_miners = [primary]
            return self._resolved_local_miners

        discovered: list[dict[str, str]] = [primary]
        with httpx.Client(timeout=0.45) as client:
            for base_url, default_label in _DEFAULT_DISCOVERY_PORTS[1:]:
                try:
                    resp = client.get(f"{base_url}/models")
                    if resp.status_code == 200:
                        picked = self._pick_model_from_v1_models(resp.json(), base_url)
                        if picked:
                            discovered.append({
                                "base_url": base_url,
                                "model": picked,
                                "display_model": canonical_model_name(picked),
                                "label": default_label,
                                "api_key": self.config.local_api_key,
                            })
                except Exception:
                    continue
        self._resolved_local_miners = discovered
        return self._resolved_local_miners

    def probe_endpoints(self) -> dict[str, Any]:
        """Probe Cortensor routers (/mcp, /delegate, /validate), Portal, and local stand-in models."""
        local_roster = self.resolve_local_miners()
        results: dict[str, Any] = {
            "timestamp": _utc_now(),
            "router_url": _safe_url(self.config.router_url),
            "local_base_url": _safe_url(self.config.local_base_url),
            "router_probes": [],
            "secondary_routes": {},
            "portal_health": None,
            "local_model": None,
            "local_miners_health": [],
        }
        headers = {"Content-Type": "application/json", "Accept": "application/json"}
        if self.config.cortensor_api_key:
            headers["Authorization"] = f"Bearer {self.config.cortensor_api_key}"

        probe_specs = [
            ("GET", f"{self.config.router_url}/api/v1/ping", None),
            ("POST", f"{self.config.router_url}/mcp", {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {},
                    "clientInfo": {"name": "quorum", "version": "0.1.0"},
                },
            }),
            ("POST", f"{self.config.router_url}/api/v1/delegate", {
                "session_id": self.config.cortensor_session_id or 1,
                "prompt": "Reply OK",
                "max_tokens": 16,
            }),
            ("POST", f"{self.config.router_url}/api/v1/validate", {
                "session_id": self.config.cortensor_session_id or 1,
                "task_id": 1,
                "miner_address": "probe",
                "result_data": "OK",
            }),
            ("POST", f"{self.config.router_url}/api/v3/delegate", {
                "objective": "Health probe",
                "input": {"kind": "text", "payload": "Reply OK"},
                "consensus": {"replicas": self.config.miners},
                "policy": {"tier": "fast"},
            }),
        ]
        with httpx.Client(timeout=min(self.config.timeout_s, 8.0)) as client:
            for method, url, payload in probe_specs:
                t0 = time.perf_counter()
                try:
                    resp = client.request(method, url, json=payload, headers=headers)
                    results["router_probes"].append({
                        "method": method,
                        "url": url,
                        "status": resp.status_code,
                        "latency_ms": round((time.perf_counter() - t0) * 1000, 1),
                        "ok": 200 <= resp.status_code < 300,
                        "snippet": resp.text[:160],
                    })
                except Exception as exc:
                    results["router_probes"].append({
                        "method": method,
                        "url": url,
                        "status": "error",
                        "latency_ms": round((time.perf_counter() - t0) * 1000, 1),
                        "ok": False,
                        "snippet": f"{type(exc).__name__}: {exc}"[:160],
                    })

            try:
                ph = client.get("https://api.cortensor.app/health")
                results["portal_health"] = {
                    "status": ph.status_code,
                    "ok": ph.status_code == 200,
                    "body": ph.json() if ph.status_code == 200 else ph.text[:160],
                }
            except Exception as exc:
                results["portal_health"] = {"status": "error", "ok": False, "error": str(exc)}

            for name, url in (
                ("router1_t1a_ping", "https://router1-t1a.cortensor.app/api/v1/ping"),
                ("rpool_ping", "https://rpool.cortensor.app/api/v1/ping"),
                ("portal_ui", "https://portal.cortensor.network/"),
                ("api_v1_models", "https://api.cortensor.app/v1/models"),
            ):
                try:
                    sr = client.get(url, headers={"User-Agent": "Mozilla/5.0"})
                    results["secondary_routes"][name] = {
                        "url": url,
                        "status": sr.status_code,
                        "ok": 200 <= sr.status_code < 300,
                        "snippet": sr.text[:140],
                    }
                except Exception as exc:
                    results["secondary_routes"][name] = {
                        "url": url,
                        "status": "error",
                        "ok": False,
                        "error": str(exc)[:140],
                    }

            try:
                lm = client.get(f"{self.config.local_base_url}/models")
                results["local_model"] = {
                    "status": lm.status_code,
                    "ok": lm.status_code == 200,
                    "body": lm.json() if lm.status_code == 200 else lm.text[:160],
                }
            except Exception as exc:
                results["local_model"] = {"status": "error", "ok": False, "error": str(exc)}

            for slot, entry in enumerate(local_roster, start=1):
                try:
                    mr = client.get(f"{entry['base_url']}/models")
                    results["local_miners_health"].append({
                        "slot": slot,
                        "label": entry["label"],
                        "base_url": _safe_url(entry["base_url"]),
                        "model": entry["display_model"],
                        "status": mr.status_code,
                        "ok": mr.status_code == 200,
                    })
                except Exception as exc:
                    results["local_miners_health"].append({
                        "slot": slot,
                        "label": entry["label"],
                        "base_url": _safe_url(entry["base_url"]),
                        "model": entry["display_model"],
                        "status": "error",
                        "ok": False,
                        "error": str(exc)[:140],
                    })
        results["portal_api"] = self.probe_portal()
        return results

    def probe_portal(self) -> dict[str, Any]:
        """GET /v1/models on the Cortensor Portal API with the user's key (key never echoed)."""
        base = _safe_url(self.config.portal_base_url)
        if not self.config.portal_api_key:
            return {"base_url": base, "ok": False, "status": "no_key",
                    "hint": "set CORTENSOR_PORTAL_API_KEY to your free Portal key"}
        try:
            with httpx.Client(timeout=15.0) as client:
                resp = client.get(
                    f"{self.config.portal_base_url}/models",
                    headers={"Authorization": f"Bearer {self.config.portal_api_key}"},
                )
            ids = []
            if resp.status_code == 200:
                data = resp.json().get("data") or []
                ids = [str(m.get("id")) for m in data if isinstance(m, dict)]
            wanted = list(self.config.portal_models)
            return {
                "base_url": base,
                "ok": resp.status_code == 200,
                "status": resp.status_code,
                "request_id": resp.headers.get("x-request-id", ""),
                "models_listed": ids,
                "configured_models": wanted,
                "configured_models_listed": [m for m in wanted if m in ids],
            }
        except Exception as exc:
            return {"base_url": base, "ok": False, "status": "error",
                    "error": self._scrub(str(exc))[:140]}

    def _call_cortensor_delegate_once(
        self,
        *,
        prompt: str,
        call_index: int,
        miner_slot: int,
        timeout_s: float,
        replicas: int = 1,
    ) -> list[MinerVote]:
        """Call Cortensor /api/v3/delegate or /api/v1/delegate; raises ProviderError or TurnTimeoutError.

        Redundancy is asked of the router itself: ``consensus.replicas`` (v3 spec,
        https://docs.cortensor.network/community-and-ecosystem/products-and-agents/corgent/delegate-and-validate-v3-spec-explicit-redundancy-and-consensus.md)
        with ``disagreement_policy: return_all`` so every replica's answer comes back in
        ``consensus.verdicts`` and is scored by our own quorum. A router that answers with a
        single result yields one vote; the caller asks for the missing slots one by one.
        """
        url_v3 = f"{self.config.router_url}/api/v3/delegate"
        headers = {"Content-Type": "application/json", "Accept": "application/json"}
        if self.config.cortensor_api_key:
            headers["Authorization"] = f"Bearer {self.config.cortensor_api_key}"

        req_id = f"cor-del-{call_index}-m{miner_slot}-{uuid.uuid4().hex[:8]}"
        payload: dict[str, Any] = {
            "request_id": req_id,
            "objective": prompt,
            "input": {"kind": "text", "payload": prompt},
            "consensus": {
                "replicas": max(1, int(replicas)),
                "aggregation": "majority",
                "disagreement_policy": "return_all",
            },
            "policy": {"tier": "safe", "timeout": int(max(1, timeout_s))},
            "model_policy": {"max_tokens": 320, "temperature": 0.2},
        }
        if self.config.cortensor_session_id > 0:
            payload["session_id"] = self.config.cortensor_session_id

        t0 = time.perf_counter()
        try:
            with httpx.Client(timeout=timeout_s) as client:
                resp = client.post(url_v3, json=payload, headers=headers)
                if resp.status_code == 404:
                    # Try v1/delegate compatibility path if v3 is not mounted
                    url_v1 = f"{self.config.router_url}/api/v1/delegate"
                    v1_payload = {
                        "session_id": self.config.cortensor_session_id or 1,
                        "prompt": prompt,
                        "max_tokens": 320,
                        "temperature": 0.2,
                    }
                    resp = client.post(url_v1, json=v1_payload, headers=headers)
        except httpx.TimeoutException as exc:
            raise TurnTimeoutError(
                f"Cortensor delegate timed out after {timeout_s:.1f}s: {exc}"
            ) from exc
        except httpx.HTTPError as exc:
            raise ProviderError(
                f"Cortensor router unreachable at {_safe_url(url_v3)}: {exc}"
            ) from exc

        latency_ms = round((time.perf_counter() - t0) * 1000, 1)
        if resp.status_code >= 500 or resp.status_code in {401, 403, 404}:
            raise ProviderError(
                f"Cortensor router HTTP {resp.status_code} at {_safe_url(str(resp.url))}"
            )
        if resp.status_code >= 400:
            raise ProviderError(f"Cortensor delegate rejected (HTTP {resp.status_code})")

        data = resp.json()
        actual_req_id = str(data.get("task_id") or data.get("request_id") or req_id)
        consensus = data.get("consensus") if isinstance(data.get("consensus"), dict) else {}
        replica_rows = [r for r in (consensus.get("verdicts") or []) if isinstance(r, dict)]
        rows = replica_rows or [data]
        votes: list[MinerVote] = []
        for i, row in enumerate(rows):
            text = self._extract_delegate_text(row)
            if not text.strip():
                continue
            slot = miner_slot + i
            votes.append(MinerVote(
                miner_id=str(row.get("miner_id") or row.get("miner") or f"cortensor-miner-{slot:02d}"),
                model=str(row.get("model") or data.get("model") or "cortensor-router"),
                output=text,
                normalized_output=normalize_text(text),
                request_id=actual_req_id if not replica_rows else f"{actual_req_id}-r{i + 1}",
                latency_ms=latency_ms,
                source="cortensor_delegate",
                is_standin=False,
            ))
        if not votes:
            raise ProviderError("Cortensor delegate returned no replica output")
        return votes

    def _call_cortensor_validate(
        self,
        *,
        prompt: str,
        candidate_output: str,
        task_id: str,
        timeout_s: float,
    ) -> tuple[str | None, float | None, str | None]:
        """Cross-check agreed candidate output via /api/v3/validate or /api/v1/validate."""
        url = f"{self.config.router_url}/api/v3/validate"
        headers = {"Content-Type": "application/json", "Accept": "application/json"}
        if self.config.cortensor_api_key:
            headers["Authorization"] = f"Bearer {self.config.cortensor_api_key}"

        val_req_id = f"cor-val-{uuid.uuid4().hex[:8]}"
        payload: dict[str, Any] = {
            "request_id": val_req_id,
            "claim": {
                "type": "issue_digest_claim",
                "description": prompt[:300],
                "output": candidate_output,
            },
            "consensus": {"replicas": self.config.miners},
            "policy": {"tier": "safe", "rules": ["accuracy", "no unsupported claims"]},
        }
        try:
            with httpx.Client(timeout=timeout_s) as client:
                resp = client.post(url, json=payload, headers=headers)
                if resp.status_code == 404:
                    resp = client.post(
                        f"{self.config.router_url}/api/v1/validate",
                        json={
                            "session_id": self.config.cortensor_session_id or 1,
                            "task_id": task_id,
                            "result_data": candidate_output,
                        },
                        headers=headers,
                    )
                if 200 <= resp.status_code < 300:
                    body = resp.json()
                    verdict = str(body.get("verdict") or ("VALID" if body.get("is_valid") else "RETRY"))
                    conf = body.get("confidence")
                    return verdict, (float(conf) if conf is not None else None), val_req_id
        except Exception:
            pass
        return None, None, None

    def retry_grounded_action(
        self,
        *,
        cluster_name: str,
        issues: list[tuple[int, str, str]],
        names: list[str],
        timeout_s: float,
        miner_slot: int = 1,
    ) -> dict[str, Any]:
        """Ask one local miner once more for a next_action that names something from the issues.

        Returns the prompt, the raw answer, the parsed next_action, model and request id; errors are
        recorded, never raised, so a failed retry leaves the honest "no grounded action" note.
        """
        lines = "\n".join(f"- #{n} {title}\n  {issue_body_text(body)}" for n, title, body in issues)
        prompt = (
            f"Cluster `{cluster_name}` of openminion/openminion issues:\n{lines}\n\n"
            "Your earlier next_action named nothing from these issues. Answer again with the same JSON "
            "decision object. The next_action must name one exact file, function, config key, command or "
            "issue number that appears in the issues above"
            + (f", for example one of: {', '.join(names)}" if names else "")
            + ". Write it as one step to take: a verb, the name, and what to change. Do not repeat the "
            "summary, do not answer with a bare path, never say no action is needed, do not invent paths."
        )
        entry: dict[str, Any] = {"cluster": cluster_name, "prompt": prompt, "next_action": "", "model": ""}
        try:
            vote = self._call_local_standin_once(
                prompt=prompt, call_index=0, miner_slot=miner_slot, timeout_s=timeout_s, temperature=0.0,
            )
        except (ProviderError, TurnTimeoutError) as exc:
            entry["error"] = str(exc)
            return entry
        decision = parse_decision(vote.output)
        entry.update(
            raw_output=vote.output,
            model=vote.model,
            request_id=vote.request_id,
            next_action=decision.next_action if decision else "",
        )
        return entry

    def _call_local_standin_once(
        self,
        *,
        prompt: str,
        call_index: int,
        miner_slot: int,
        timeout_s: float,
        temperature: float = 0.15,
    ) -> MinerVote:
        """Invoke real local open model (MLX / Ollama OpenAI-compatible endpoint)."""
        roster = self.resolve_local_miners()
        target = roster[(miner_slot - 1) % len(roster)]
        url = f"{target['base_url']}/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {target.get('api_key', self.config.local_api_key)}",
        }
        req_id = f"local-standin-{call_index}-m{miner_slot}-{uuid.uuid4().hex[:8]}"
        payload = {
            "model": target["model"],
            "messages": [
                {
                    "role": "system",
                    "content": DECISION_SYSTEM_PROMPT,
                },
                {"role": "user", "content": prompt},
            ],
            "max_tokens": 400,
            "temperature": temperature,
            "chat_template_kwargs": {"enable_thinking": False},
        }
        t0 = time.perf_counter()
        try:
            with httpx.Client(timeout=timeout_s) as client:
                resp = client.post(url, json=payload, headers=headers)
        except httpx.TimeoutException as exc:
            raise TurnTimeoutError(
                f"Local stand-in model timed out after {timeout_s:.1f}s"
            ) from exc
        except httpx.HTTPError as exc:
            raise ProviderError(
                f"Local stand-in endpoint unreachable at {_safe_url(url)}: {exc}"
            ) from exc

        latency_ms = round((time.perf_counter() - t0) * 1000, 1)
        if resp.status_code >= 400:
            raise ProviderError(f"Local stand-in HTTP {resp.status_code} at {_safe_url(url)}")

        body = resp.json()
        choices = body.get("choices") or []
        content = ""
        if choices and isinstance(choices[0], dict):
            msg = choices[0].get("message") or {}
            content = str(msg.get("content") or choices[0].get("text") or "").strip()
        model_used = canonical_model_name(str(body.get("model") or target["model"]), label=target.get("display_model"))
        if target.get("display_model") and "/" in target["display_model"] and model_used.startswith("/"):
            model_used = target["display_model"]
        actual_id = str(body.get("id") or req_id)
        return MinerVote(
            miner_id=f"local-standin-m{miner_slot}",
            model=model_used,
            output=content,
            normalized_output=normalize_text(content),
            request_id=actual_id,
            latency_ms=latency_ms,
            source="local_standin",
            is_standin=True,
        )

    def _scrub(self, text: str) -> str:
        key = self.config.portal_api_key
        return text.replace(key, "<redacted>") if key else text

    def _log_portal_attempt(self, entry: dict[str, Any]) -> None:
        if not self.config.portal_log_path:
            return
        path = Path(self.config.portal_log_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        line = self._scrub(json.dumps(entry, ensure_ascii=True))
        with self._portal_lock, path.open("a", encoding="utf-8") as fh:
            fh.write(line + "\n")

    def _call_portal_once(
        self,
        *,
        prompt: str,
        call_index: int,
        miner_slot: int,
        model: str,
    ) -> MinerVote:
        """One OpenAI-style chat call to the Cortensor Portal for one miner slot (raises on any failure)."""
        if not self.config.portal_api_key:
            raise ProviderError("CORTENSOR_PORTAL_API_KEY not set")
        with self._portal_lock:
            open_breaker = self._portal_timeouts.get(model, 0) >= PORTAL_BREAKER_TIMEOUTS
        if open_breaker:
            raise TurnTimeoutError(
                f"portal model {model} skipped: {PORTAL_BREAKER_TIMEOUTS} timeouts in a row earlier this run"
            )
        url = f"{self.config.portal_base_url}/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.config.portal_api_key}",
        }
        payload = {
            "model": model,
            "messages": [
                {
                    "role": "system",
                    "content": DECISION_SYSTEM_PROMPT,
                },
                {"role": "user", "content": prompt},
            ],
            # Thinking models (gemma4) spend tokens on reasoning first; 320 left the answer empty.
            "max_tokens": PORTAL_MAX_TOKENS,
            "temperature": 0.05 if miner_slot == 1 else 0.15,
        }
        t0 = time.perf_counter()
        entry: dict[str, Any] = {
            "ts": _utc_now(),
            "call_index": call_index,
            "slot": miner_slot,
            "model": model,
        }
        try:
            with httpx.Client(timeout=self.config.portal_timeout_s) as client:
                resp = client.post(url, json=payload, headers=headers)
        except httpx.TimeoutException as exc:
            with self._portal_lock:
                self._portal_timeouts[model] = self._portal_timeouts.get(model, 0) + 1
            entry.update(outcome="timeout", latency_ms=round((time.perf_counter() - t0) * 1000, 1))
            self._log_portal_attempt(entry)
            raise TurnTimeoutError(
                f"portal model {model} timed out after {self.config.portal_timeout_s:.0f}s"
            ) from exc
        except httpx.HTTPError as exc:
            entry.update(outcome="error", error=type(exc).__name__)
            self._log_portal_attempt(entry)
            raise ProviderError(self._scrub(f"portal unreachable at {_safe_url(url)}: {exc}")) from exc

        latency_ms = round((time.perf_counter() - t0) * 1000, 1)
        gw_id = resp.headers.get("x-request-id", "")
        entry.update(latency_ms=latency_ms, http=resp.status_code, request_id=gw_id)
        if resp.status_code >= 400:
            entry.update(outcome="http_error", error=self._scrub(resp.text[:200]))
            self._log_portal_attempt(entry)
            kind = "429 quota" if resp.status_code == 429 else f"HTTP {resp.status_code}"
            raise ProviderError(self._scrub(f"portal model {model} {kind} ({gw_id}): {resp.text[:160]}"))
        with self._portal_lock:
            self._portal_timeouts[model] = 0
        body = resp.json()
        content = self._extract_delegate_text(body) if body.get("choices") else ""
        usage = body.get("usage") or {}
        finish = ""
        if isinstance(body.get("choices"), list) and body["choices"] and isinstance(body["choices"][0], dict):
            finish = str(body["choices"][0].get("finish_reason") or "")
        if not content:
            entry.update(outcome="empty", usage=usage, finish_reason=finish)
            self._log_portal_attempt(entry)
            raise ProviderError(f"portal model {model} returned empty content (finish={finish}, {gw_id})")
        if parse_decision(content) is None:
            # A slot that did not commit to a decision is a failed slot, never a dissenting vote.
            entry.update(outcome="unparsed", usage=usage, finish_reason=finish)
            self._log_portal_attempt(entry)
            raise ProviderError(f"portal model {model} gave no parsable decision (finish={finish}, {gw_id})")
        entry.update(outcome="ok", usage=usage)
        self._log_portal_attempt(entry)
        return MinerVote(
            miner_id=f"portal-m{miner_slot}",
            model=f"cortensor-portal/{model}",
            output=content,
            normalized_output=normalize_text(content),
            request_id=gw_id or str(body.get("id") or f"portal-{call_index}-m{miner_slot}"),
            latency_ms=latency_ms,
            source="cortensor_portal",
            is_standin=False,
        )

    def _portal_slot_vote(self, *, prompt: str, call_index: int, miner_slot: int, timeout_s: float) -> MinerVote:
        """Portal vote for one slot; a timeout, 429 or error falls back to the local miner, labelled FALLBACK."""
        models = self.config.portal_models or list(PORTAL_DEFAULT_MODELS)
        model = models[(miner_slot - 1) % len(models)]
        try:
            return self._call_portal_once(
                prompt=prompt, call_index=call_index, miner_slot=miner_slot, model=model
            )
        except (TurnTimeoutError, ProviderError) as exc:
            reason = self._scrub(str(exc))
        fb = self._call_local_standin_once(
            prompt=prompt,
            call_index=call_index,
            miner_slot=miner_slot,
            timeout_s=timeout_s,
            temperature=0.05 if miner_slot == 1 else 0.15,
        )
        return fb.model_copy(update={
            "miner_id": f"STANDIN-m{miner_slot}",
            "model": f"stand-in:{fb.model}",
            "standin_reason": f"portal {model} -> local stand-in: {reason}"[:300],
        })

    @staticmethod
    def _extract_delegate_text(data: dict[str, Any]) -> str:
        if isinstance(data.get("content"), str) and data["content"].strip():
            return data["content"].strip()
        if isinstance(data.get("result"), str) and data["result"].strip():
            return data["result"].strip()
        choices = data.get("choices")
        if isinstance(choices, list) and choices and isinstance(choices[0], dict):
            msg = choices[0].get("message") or {}
            if isinstance(msg, dict) and str(msg.get("content") or "").strip():
                return str(msg["content"]).strip()
            if str(choices[0].get("text") or "").strip():
                return str(choices[0]["text"]).strip()
        # Never turn the response envelope into a vote: an empty answer is an empty answer.
        return ""

    def run_consensus_call(
        self,
        *,
        call_index: int,
        claim_id: str,
        cluster_name: str,
        issue_numbers: list[int],
        prompt: str,
        approval_callback: Callable[[ConsensusResult], tuple[str, str]] | None = None,
        timeout_override_s: float | None = None,
    ) -> ConsensusResult:
        """Run N-miner consensus via Cortensor (/delegate+/validate) with stand-ins, retry, and approval gate."""
        effective_timeout = timeout_override_s if timeout_override_s is not None else self.config.timeout_s
        if self.config.force_timeout_call == call_index:
            effective_timeout = min(effective_timeout, 0.001)

        used_standin = False
        standin_reason: str | None = None
        votes: list[MinerVote] = []

        try:
            votes = self._collect_votes(
                prompt=prompt,
                call_index=call_index,
                timeout_s=effective_timeout,
                use_cortensor=self.config.prefer_cortensor,
            )
        except TurnTimeoutError as exc:
            return ConsensusResult(
                call_index=call_index,
                claim_id=claim_id,
                cluster_name=cluster_name,
                issue_numbers=issue_numbers,
                prompt=prompt,
                miners=[],
                agreement_score=0.0,
                threshold=self.config.threshold,
                status="TIMEOUT",
                disagreement_reason=f"TurnTimeoutError: {exc}",
                timestamp=_utc_now(),
                replay_inputs={
                    "threshold": self.config.threshold,
                    "miners": self.config.miners,
                    "timeout_s": effective_timeout,
                    "forced_timeout": True,
                },
            )
        except ProviderError as exc:
            used_standin = True
            standin_reason = str(exc)
            try:
                votes = self._collect_votes(
                    prompt=prompt,
                    call_index=call_index,
                    timeout_s=effective_timeout,
                    use_cortensor=False,
                )
            except TurnTimeoutError as fb_to:
                return ConsensusResult(
                    call_index=call_index,
                    claim_id=claim_id,
                    cluster_name=cluster_name,
                    issue_numbers=issue_numbers,
                    prompt=prompt,
                    miners=[],
                    agreement_score=0.0,
                    threshold=self.config.threshold,
                    status="TIMEOUT",
                    standin_reason=standin_reason,
                    disagreement_reason=f"TurnTimeoutError during stand-in call: {fb_to}",
                    timestamp=_utc_now(),
                    replay_inputs={
                        "threshold": self.config.threshold,
                        "miners": self.config.miners,
                        "timeout_s": effective_timeout,
                    },
                )

        portal = self.config.backend == "portal"
        if portal and any(v.is_standin for v in votes) and not used_standin:
            used_standin = True
            standin_reason = next((v.standin_reason for v in votes if v.standin_reason), "portal slot fell back to local")

        # Inject split-vote fault on the target call if requested (T2 test/demo).
        injected_split = False
        if self.config.inject_split_call == call_index and len(votes) >= 2:
            injected_split = True
            votes = self._apply_split_fault(votes, issue_numbers)

        eval_first = score_miner_votes(votes, threshold=self.config.threshold)
        retried = False
        retry_votes: list[MinerVote] = []
        final_votes = votes
        final_eval = eval_first

        if eval_first.is_split:
            retried = True
            try:
                retry_votes = self._collect_votes(
                    prompt=prompt,
                    call_index=call_index,
                    timeout_s=effective_timeout,
                    use_cortensor=(portal or not used_standin) and self.config.prefer_cortensor,
                )
            except ProviderError as exc:
                used_standin = True
                standin_reason = standin_reason or str(exc)
                retry_votes = self._collect_votes(
                    prompt=prompt,
                    call_index=call_index,
                    timeout_s=effective_timeout,
                    use_cortensor=False,
                )
            if injected_split and len(retry_votes) >= 2:
                retry_votes = self._apply_split_fault(retry_votes, issue_numbers)
            final_votes = retry_votes
            if portal and any(v.is_standin for v in retry_votes) and not used_standin:
                used_standin = True
                standin_reason = next((v.standin_reason for v in retry_votes if v.standin_reason), "portal slot fell back to local")
            final_eval = score_miner_votes(retry_votes, threshold=self.config.threshold)

        validate_verdict = None
        validate_conf = None
        validate_req_id = None
        if not portal and not used_standin and not final_eval.is_split and final_votes:
            validate_verdict, validate_conf, validate_req_id = self._call_cortensor_validate(
                prompt=prompt,
                candidate_output=final_eval.agreed_text,
                task_id=final_votes[0].request_id,
                timeout_s=effective_timeout,
            )

        validate_rejected = bool(
            validate_verdict and validate_verdict.strip().upper() in {"INVALID", "RETRY", "REJECT", "FAIL"}
        )
        hold_reason = final_eval.disagreement_reason
        if validate_rejected and not hold_reason:
            hold_reason = f"Cortensor /validate verdict={validate_verdict} ({validate_req_id}) rejected or requested retry"

        status: str
        approval_decision: str = "not_needed"
        approval_id: str | None = None
        req_ids = [v.request_id for v in final_votes]
        if validate_req_id:
            req_ids.append(validate_req_id)

        if final_eval.is_split or validate_rejected:
            draft = ConsensusResult(
                call_index=call_index,
                claim_id=claim_id,
                cluster_name=cluster_name,
                issue_numbers=issue_numbers,
                prompt=prompt,
                miners=final_votes,
                agreement_score=final_eval.agreement_score,
                threshold=self.config.threshold,
                status="UNVERIFIED",
                retried=retried,
                retry_miners=votes if retried else [],
                agreed_text=final_eval.agreed_text,
                priority=final_eval.agreed_priority,
                priority_votes=_priority_votes(final_votes, final_eval.agreed_priority),
                priority_disputed=final_eval.priority_disputed,
                priority_breakdown=final_eval.priority_breakdown,
                next_action=final_eval.agreed_action,
                validate_verdict=validate_verdict,
                validate_confidence=validate_conf,
                validate_request_id=validate_req_id,
                disagreement_reason=hold_reason,
                standin_reason=standin_reason,
                request_ids=req_ids,
                timestamp=_utc_now(),
            )
            if approval_callback is not None:
                decision, aid = approval_callback(draft)
                approval_decision = decision
                approval_id = aid
                if decision == "allow_once":
                    # The operator's allow is recorded, but a split never becomes VERIFIED or FALLBACK.
                    status = "OVERRIDDEN"
                else:
                    status = "UNVERIFIED"
            else:
                status = "UNVERIFIED"
        else:
            status = "FALLBACK" if used_standin else "VERIFIED"

        return ConsensusResult(
            call_index=call_index,
            claim_id=claim_id,
            cluster_name=cluster_name,
            issue_numbers=issue_numbers,
            prompt=prompt,
            miners=final_votes,
            agreement_score=final_eval.agreement_score,
            threshold=self.config.threshold,
            status=status,  # type: ignore[arg-type]
            retried=retried,
            retry_miners=votes if retried else [],
            approval_decision=approval_decision,  # type: ignore[arg-type]
            approval_id=approval_id,
            agreed_text=final_eval.agreed_text,
            priority=final_eval.agreed_priority,
            priority_votes=_priority_votes(final_votes, final_eval.agreed_priority),
            priority_disputed=final_eval.priority_disputed,
            priority_breakdown=final_eval.priority_breakdown,
            next_action=final_eval.agreed_action,
            validate_verdict=validate_verdict,
            validate_confidence=validate_conf,
            validate_request_id=validate_req_id,
            request_ids=req_ids,
            disagreement_reason=hold_reason,
            standin_reason=standin_reason,
            timestamp=_utc_now(),
            replay_inputs={
                "threshold": self.config.threshold,
                "miners": self.config.miners,
                "backend": self.config.backend,
                "portal_votes": sum(1 for v in final_votes if v.source == "cortensor_portal"),
                "standin_votes": sum(1 for v in final_votes if v.is_standin),
                "injected_split": injected_split,
                "used_standin": used_standin,
            },
        )

    def _collect_votes(
        self,
        *,
        prompt: str,
        call_index: int,
        timeout_s: float,
        use_cortensor: bool,
    ) -> list[MinerVote]:
        votes: list[MinerVote] = []
        if use_cortensor and self.config.backend == "portal":
            # One Portal chat call per slot, each slot on a distinct model, in parallel.
            with ThreadPoolExecutor(max_workers=self.config.miners) as pool:
                futures = [
                    pool.submit(
                        self._portal_slot_vote,
                        prompt=prompt,
                        call_index=call_index,
                        miner_slot=slot,
                        timeout_s=timeout_s,
                    )
                    for slot in range(1, self.config.miners + 1)
                ]
                return [f.result() for f in futures]
        if use_cortensor:
            # One delegate asking the router for all replicas; top up per slot if it returns fewer.
            votes = self._call_cortensor_delegate_once(
                prompt=prompt,
                call_index=call_index,
                miner_slot=1,
                timeout_s=timeout_s,
                replicas=self.config.miners,
            )[: self.config.miners]
            while len(votes) < self.config.miners:
                votes.extend(self._call_cortensor_delegate_once(
                    prompt=prompt,
                    call_index=call_index,
                    miner_slot=len(votes) + 1,
                    timeout_s=timeout_s,
                )[: self.config.miners - len(votes)])
            return votes
        for slot in range(1, self.config.miners + 1):
            votes.append(self._call_local_standin_once(
                prompt=prompt,
                call_index=call_index,
                miner_slot=slot,
                timeout_s=timeout_s,
                temperature=0.05 if slot == 1 else 0.15,
            ))
        return votes

    @staticmethod
    def _apply_split_fault(votes: list[MinerVote], issue_numbers: list[int]) -> list[MinerVote]:
        """Inject a deterministic dissenting miner output so split->retry->approval fires."""
        issue_tag = f"#{issue_numbers[0]}" if issue_numbers else "#0"
        # The dissenters commit to a different subsystem label, so this is a real decision split.
        honest = next((d for v in votes if (d := parse_decision(v.output)) is not None), None)
        wrong = [lb for lb in ("tools_and_security", "ci_and_release", "docs_and_dx") if not honest or lb != honest.label]
        wrong += [lb for lb in DECISION_LABELS if lb not in wrong and (not honest or lb != honest.label)]
        issues = [issue_numbers[0]] if issue_numbers else []
        dissent_A = json.dumps({
            "label": wrong[0],
            "issues": issues,
            "summary": (
                f"Issue {issue_tag} solely concerns workspace trust defaults and read-only path "
                f"confinement during bare CLI startup outside a git worktree."
            ),
        })
        dissent_B = json.dumps({
            "label": wrong[1],
            "issues": issues,
            "summary": (
                f"Issue {issue_tag} is an unrelated Windows UTF-8 BOM JSON decoder crash in "
                f"legacy provider migration parsing."
            ),
        })
        updated = list(votes)
        # Ensure at least two miners diverge sharply from miner 1 so score < threshold
        updated[-1] = MinerVote(
            miner_id=f"{votes[-1].miner_id}-injected",
            model=votes[-1].model,
            output=dissent_A,
            normalized_output=normalize_text(dissent_A),
            request_id=f"{votes[-1].request_id}-split",
            latency_ms=votes[-1].latency_ms,
            source="injected_fault",
            is_standin=votes[-1].is_standin,
            standin_reason=votes[-1].standin_reason,
        )
        if len(updated) >= 3:
            updated[-2] = MinerVote(
                miner_id=f"{votes[-2].miner_id}-injected",
                model=votes[-2].model,
                output=dissent_B,
                normalized_output=normalize_text(dissent_B),
                request_id=f"{votes[-2].request_id}-split",
                latency_ms=votes[-2].latency_ms,
                source="injected_fault",
                is_standin=votes[-2].is_standin,
                standin_reason=votes[-2].standin_reason,
            )
        return updated


def append_probe_history(report: dict[str, Any], log_path: Path) -> None:
    """Append a structured probe snapshot to evidence/probe-history.jsonl."""
    log_path.parent.mkdir(parents=True, exist_ok=True)
    compact_probes = [
        {
            "url": p.get("url"),
            "status": p.get("status"),
            "snippet": str(p.get("snippet") or "")[:80],
        }
        for p in report.get("router_probes", [])
    ]
    for name, sec in (report.get("secondary_routes") or {}).items():
        if isinstance(sec, dict):
            compact_probes.append({
                "url": sec.get("url"),
                "status": sec.get("status"),
                "snippet": str(sec.get("snippet") or sec.get("error") or "")[:80],
            })
    ph = report.get("portal_health") or {}
    if isinstance(ph, dict):
        compact_probes.append({
            "url": "https://api.cortensor.app/health",
            "status": ph.get("status"),
            "snippet": str(ph.get("body") or "")[:80],
        })
    row = {
        "timestamp_utc": report.get("timestamp") or _utc_now(),
        "probes": compact_probes,
        "local_miners_health": report.get("local_miners_health", []),
    }
    with log_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=True) + "\n")


def replay_consensus_record(record: dict[str, Any]) -> ConsensusResult:
    """Re-score a stored ConsensusResult deterministically with zero network calls."""
    stored = ConsensusResult.model_validate(record)
    if stored.status == "TIMEOUT":
        return stored
    reeval = score_miner_votes(stored.miners, threshold=stored.threshold)
    replayed_status = stored.status
    if reeval.is_split:
        replayed_status = "OVERRIDDEN" if stored.approval_decision == "allow_once" else "UNVERIFIED"
    return stored.model_copy(
        update={
            "agreement_score": reeval.agreement_score,
            "agreed_text": reeval.agreed_text,
            "disagreement_reason": reeval.disagreement_reason,
            "status": replayed_status,
            "priority_disputed": reeval.priority_disputed,
            "priority_breakdown": reeval.priority_breakdown,
        }
    )


def _priority_votes(votes: list[MinerVote], priority: str) -> str:
    """How many miners gave the agreed priority, as "k/n" ("" when no priority was voted)."""
    if not priority or not votes:
        return ""
    k = 0
    for v in votes:
        d = parse_decision(v.output)
        if d is not None and d.priority == priority:
            k += 1
    return f"{k}/{len(votes)}"
