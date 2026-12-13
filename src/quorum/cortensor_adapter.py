"""Cortensor /delegate + /validate adapter with local open-model fallback."""

from __future__ import annotations

import json
import os
import time
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable
from urllib.parse import urlparse

import httpx
from openminion import ProviderError, TurnTimeoutError

from quorum.consensus import normalize_text, score_miner_votes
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


@dataclass
class AdapterConfig:
    """Runtime configuration for Quorum's Cortensor + fallback adapter."""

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
        )


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _safe_url(url: str) -> str:
    parsed = urlparse(url)
    return f"{parsed.scheme}://{parsed.netloc}{parsed.path}"


class CortensorConsensusClient:
    """Executes model calls via Cortensor /delegate + /validate, or falls back cleanly."""

    def __init__(self, config: AdapterConfig) -> None:
        self.config = config
        self._resolved_local_miners: list[dict[str, str]] | None = None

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
        """Probe Cortensor routers (/mcp, /delegate, /validate), Portal, and local fallback models."""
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
        return results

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
            "model_policy": {"max_tokens": 220, "temperature": 0.2},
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
                        "max_tokens": 220,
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
                f"Cortensor router HTTP {resp.status_code} at {_safe_url(str(resp.url))}: "
                f"{resp.text[:140]}"
            )
        if resp.status_code >= 400:
            raise ProviderError(f"Cortensor delegate rejected ({resp.status_code}): {resp.text[:140]}")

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
                is_fallback=False,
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

    def _call_local_fallback_once(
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
        req_id = f"local-fb-{call_index}-m{miner_slot}-{uuid.uuid4().hex[:8]}"
        payload = {
            "model": target["model"],
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are an exact technical issue summarizer. Answer in 1 crisp, "
                        "factual sentence citing exact issue numbers. Do not speculate."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            "max_tokens": 320,
            "temperature": temperature,
            "chat_template_kwargs": {"enable_thinking": False},
        }
        t0 = time.perf_counter()
        try:
            with httpx.Client(timeout=timeout_s) as client:
                resp = client.post(url, json=payload, headers=headers)
        except httpx.TimeoutException as exc:
            raise TurnTimeoutError(
                f"Local fallback model timed out after {timeout_s:.1f}s"
            ) from exc
        except httpx.HTTPError as exc:
            raise ProviderError(
                f"Local fallback endpoint unreachable at {_safe_url(url)}: {exc}"
            ) from exc

        latency_ms = round((time.perf_counter() - t0) * 1000, 1)
        if resp.status_code >= 400:
            raise ProviderError(f"Local fallback HTTP {resp.status_code}: {resp.text[:160]}")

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
            miner_id=f"local-fallback-m{miner_slot}",
            model=model_used,
            output=content,
            normalized_output=normalize_text(content),
            request_id=actual_id,
            latency_ms=latency_ms,
            source="local_fallback",
            is_fallback=True,
        )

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
        return json.dumps(data, ensure_ascii=True)[:400]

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
        """Run N-miner consensus via Cortensor (/delegate+/validate) with fallback, retry, and approval gate."""
        effective_timeout = timeout_override_s if timeout_override_s is not None else self.config.timeout_s
        if self.config.force_timeout_call == call_index:
            effective_timeout = min(effective_timeout, 0.001)

        used_fallback = False
        fallback_reason: str | None = None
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
            used_fallback = True
            fallback_reason = str(exc)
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
                    fallback_reason=fallback_reason,
                    disagreement_reason=f"TurnTimeoutError during fallback: {fb_to}",
                    timestamp=_utc_now(),
                    replay_inputs={
                        "threshold": self.config.threshold,
                        "miners": self.config.miners,
                        "timeout_s": effective_timeout,
                    },
                )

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
                    use_cortensor=not used_fallback and self.config.prefer_cortensor,
                )
            except ProviderError as exc:
                used_fallback = True
                fallback_reason = fallback_reason or str(exc)
                retry_votes = self._collect_votes(
                    prompt=prompt,
                    call_index=call_index,
                    timeout_s=effective_timeout,
                    use_cortensor=False,
                )
            if injected_split and len(retry_votes) >= 2:
                retry_votes = self._apply_split_fault(retry_votes, issue_numbers)
            final_votes = retry_votes
            final_eval = score_miner_votes(retry_votes, threshold=self.config.threshold)

        validate_verdict = None
        validate_conf = None
        validate_req_id = None
        if not used_fallback and not final_eval.is_split and final_votes:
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
                validate_verdict=validate_verdict,
                validate_confidence=validate_conf,
                validate_request_id=validate_req_id,
                disagreement_reason=hold_reason,
                fallback_reason=fallback_reason,
                request_ids=req_ids,
                timestamp=_utc_now(),
            )
            if approval_callback is not None:
                decision, aid = approval_callback(draft)
                approval_decision = decision
                approval_id = aid
                if decision == "allow_once":
                    status = "FALLBACK" if used_fallback else "VERIFIED"
                else:
                    status = "UNVERIFIED"
            else:
                status = "UNVERIFIED"
        else:
            status = "FALLBACK" if used_fallback else "VERIFIED"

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
            validate_verdict=validate_verdict,
            validate_confidence=validate_conf,
            validate_request_id=validate_req_id,
            request_ids=req_ids,
            disagreement_reason=hold_reason,
            fallback_reason=fallback_reason,
            timestamp=_utc_now(),
            replay_inputs={
                "threshold": self.config.threshold,
                "miners": self.config.miners,
                "injected_split": injected_split,
                "used_fallback": used_fallback,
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
            votes.append(self._call_local_fallback_once(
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
        dissent_A = (
            f"Issue {issue_tag} solely concerns workspace trust defaults and read-only path "
            f"confinement during bare CLI startup outside a git worktree."
        )
        dissent_B = (
            f"Issue {issue_tag} is an unrelated Windows UTF-8 BOM JSON decoder crash in "
            f"legacy provider migration parsing."
        )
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
            is_fallback=votes[-1].is_fallback,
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
                is_fallback=votes[-2].is_fallback,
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
    if reeval.is_split and stored.approval_decision != "allow_once":
        replayed_status = "UNVERIFIED"
    return stored.model_copy(
        update={
            "agreement_score": reeval.agreement_score,
            "agreed_text": reeval.agreed_text,
            "disagreement_reason": reeval.disagreement_reason,
            "status": replayed_status,
        }
    )
