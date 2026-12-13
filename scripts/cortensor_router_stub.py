#!/usr/bin/env python3
"""Local stub of the Cortensor router contract (/delegate + /validate).

This is a STUB of the wire contract, not the live Cortensor network. It exists
so anyone can prove offline that Quorum's adapter speaks the router's request
and response shapes; the public routers answered HTTP 502/404 during the
hackathon window (evidence/probe-history.jsonl).

Contract sources. Field names come from the files listed below (no published
Cortensor spec was available); required/optional and types are inferred from
what the adapter sends (main call path and probe_endpoints) and are
unconfirmed against a live router:
  * Endpoint paths: NOTICE section 2 (/api/v1|v2|v3/delegate, /validate, /mcp).
  * v3 delegate/validate request fields: src/quorum/cortensor_adapter.py
    (_call_cortensor_delegate_once, _call_cortensor_validate, probe_endpoints).
  * v1 delegate shape: the adapter. Its four fields session_id / prompt /
    max_tokens / temperature are a subset of what the openminion Cortensor
    provider sends to /api/v2/completions
    (openminion/modules/llm/providers/cortensor/adapter.py, completion payload).
  * Response fields read by the adapter: request_id|task_id, miner_id, model,
    content|result|choices[0], verdict|is_valid, confidence (model and
    miner_id are optional for the adapter). The values are stub-made, and
    GET /api/v1/ping {"status": "ok"} is a stub-only liveness route.

Behaviour:
  * Every request body is checked against the schema below. A missing field,
    an unknown field or a wrong type returns HTTP 400 with a message.
  * Three miners answer each call. mode="agree" gives all three the same
    answer; mode="split" gives three different answers. split_calls lets one
    call index split while the others agree (Quorum's demo splits call 7).
  * /validate answers VALID with confidence 0.94 (or validate_verdict).
  * v3_enabled=False makes every /api/v3/* path answer 404, which drives the
    adapter onto its /api/v1/* compatibility path.

Run:  python scripts/cortensor_router_stub.py --port 8787 --mode agree
"""
from __future__ import annotations

import argparse
import json
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

# field -> (type or tuple of types, required). Nested dicts use a sub-schema.
_NUM = (int, float)
SCHEMAS: dict[str, dict[str, Any]] = {
    "/api/v3/delegate": {
        "request_id": (str, False),  # probe_endpoints omits it
        "objective": (str, True),
        "input": ({"kind": (str, True), "payload": (str, True)}, True),
        # aggregation + disagreement_policy: v3 explicit-redundancy spec; the stub
        # answers one result per delegate, so the adapter tops up the other slots.
        "consensus": ({"replicas": (int, True), "aggregation": (str, False),
                       "disagreement_policy": (str, False)}, True),
        "policy": ({"tier": (str, True), "timeout": (int, False)}, True),
        "model_policy": ({"max_tokens": (int, False), "temperature": (_NUM, False)}, False),
        "session_id": (int, False),
    },
    "/api/v3/validate": {
        "request_id": (str, True),
        "claim": ({"type": (str, True), "description": (str, True), "output": (str, True)}, True),
        "consensus": ({"replicas": (int, True)}, True),
        "policy": ({"tier": (str, True), "rules": (list, False)}, True),
    },
    "/api/v1/delegate": {
        "session_id": (int, True),
        "prompt": (str, True),
        "max_tokens": (int, False),
        "temperature": (_NUM, False),
    },
    "/api/v1/validate": {
        "session_id": (int, True),
        "task_id": ((str, int), True),  # probe_endpoints sends int 1
        "result_data": (str, True),
        "miner_address": (str, False),
    },
}

AGREE_ANSWER = (
    "Issues 1089, 1092 and 1104 share one root cause: the session token "
    "refresh races the retry loop. Fix the refresh lock first."
)
SPLIT_ANSWERS = (
    "Issue 1089 is a documentation typo; nothing to fix in code.",
    "Issue 2201 is a GPU driver crash on startup, unrelated to sessions.",
    "Close issue 3310 as duplicate; the billing export timezone is wrong.",
)
_CALL_RE = re.compile(r"^cor-del-(\d+)-m(\d+)-")


def check_schema(body: Any, schema: dict[str, Any], where: str = "body") -> str | None:
    """Return an error message, or None when the body matches the schema."""
    if not isinstance(body, dict):
        return f"{where} must be a JSON object"
    for key in body:
        if key not in schema:
            return f"unknown field '{where}.{key}'"
    for key, (kind, required) in schema.items():
        if key not in body:
            if required:
                return f"missing field '{where}.{key}'"
            continue
        val = body[key]
        if isinstance(kind, dict):
            err = check_schema(val, kind, f"{where}.{key}")
            if err:
                return err
        elif isinstance(val, bool) or not isinstance(val, kind):
            name = kind.__name__ if isinstance(kind, type) else " or ".join(k.__name__ for k in kind)
            return f"field '{where}.{key}' must be {name}"
    return None


class StubState:
    def __init__(self, mode: str = "agree", split_calls: set[int] | None = None,
                 v3_enabled: bool = True, validate_verdict: str = "VALID") -> None:
        self.mode = mode
        self.split_calls = set(split_calls or ())
        self.v3_enabled = v3_enabled
        self.validate_verdict = validate_verdict
        self.log: list[dict[str, Any]] = []
        self.lock = threading.Lock()
        self._v1_count = 0

    def answer(self, call_index: int | None, slot: int) -> str:
        split = self.mode == "split" or (call_index is not None and call_index in self.split_calls)
        return SPLIT_ANSWERS[(slot - 1) % 3] if split else AGREE_ANSWER


class StubHandler(BaseHTTPRequestHandler):
    state: StubState  # set by make_server

    def log_message(self, *_args: Any) -> None:  # keep test output quiet
        return

    def _send(self, code: int, payload: dict[str, Any]) -> None:
        raw = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:
        if self.path == "/api/v1/ping":
            self._send(200, {"status": "ok"})
        else:
            self._send(404, {"error": f"no route {self.path}"})

    def do_POST(self) -> None:
        st = self.state
        path = self.path
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length)
        entry: dict[str, Any] = {"path": path, "status": None, "error": None}
        with st.lock:
            st.log.append(entry)
        if path not in SCHEMAS:
            entry["status"] = 404
            return self._send(404, {"error": f"no route {path}"})
        if path.startswith("/api/v3/") and not st.v3_enabled:
            entry["status"] = 404
            return self._send(404, {"error": "v3 not mounted on this stub"})
        if "json" not in (self.headers.get("Content-Type") or ""):
            entry.update(status=400, error="Content-Type must be application/json")
            return self._send(400, {"error": entry["error"]})
        try:
            body = json.loads(raw or b"null")
        except json.JSONDecodeError as exc:
            entry.update(status=400, error=f"invalid JSON: {exc}")
            return self._send(400, {"error": entry["error"]})
        entry["body"] = body
        err = check_schema(body, SCHEMAS[path])
        if err:
            entry.update(status=400, error=err)
            return self._send(400, {"error": err})
        entry["status"] = 200
        if path == "/api/v3/delegate":
            rid = body.get("request_id", "stub-probe")
            m = _CALL_RE.match(rid)
            call, slot = (int(m.group(1)), int(m.group(2))) if m else (None, 1)
            return self._send(200, {
                "request_id": rid,
                "miner_id": f"stub-miner-{slot:02d}",
                "model": "stub-router",
                "content": st.answer(call, slot),
            })
        if path == "/api/v1/delegate":
            with st.lock:
                st._v1_count += 1
                slot = (st._v1_count - 1) % 3 + 1
            return self._send(200, {
                "task_id": f"stub-task-{st._v1_count}",
                "miner_id": f"stub-miner-{slot:02d}",
                "model": "stub-router",
                "result": st.answer(None, slot),
            })
        if path == "/api/v3/validate":
            return self._send(200, {"request_id": body["request_id"],
                                    "verdict": st.validate_verdict, "confidence": 0.94})
        return self._send(200, {"is_valid": st.validate_verdict == "VALID", "confidence": 0.94})


def make_server(port: int = 0, **state_kwargs: Any) -> tuple[ThreadingHTTPServer, StubState, str]:
    """Start the stub in a daemon thread; returns (server, state, base_url)."""
    state = StubState(**state_kwargs)
    handler = type("BoundStubHandler", (StubHandler,), {"state": state})
    srv = ThreadingHTTPServer(("127.0.0.1", port), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, state, f"http://127.0.0.1:{srv.server_address[1]}"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--port", type=int, default=8787)
    ap.add_argument("--mode", choices=["agree", "split"], default="agree")
    ap.add_argument("--split-call", type=int, action="append", default=[])
    ap.add_argument("--no-v3", action="store_true", help="answer 404 on /api/v3/* (v1 path)")
    args = ap.parse_args()
    srv, _, url = make_server(args.port, mode=args.mode, split_calls=set(args.split_call),
                              v3_enabled=not args.no_v3)
    print(f"Cortensor router STUB (not the live network) on {url}", flush=True)
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        srv.shutdown()


if __name__ == "__main__":
    main()
