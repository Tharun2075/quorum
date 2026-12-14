"""Local judge router: one OpenAI-style base url for the OpenMinion agent, two model servers behind it.

OpenMinion sends every agent call (decide, act, reflect) to one provider base url, and its provider
bridge keeps the agent model on the wire even for the reflect model (OPENMINION_BRAIN_REFLECT_MODEL).
The closure judge must return a ClosureJudgment through the forced `submit_output` tool.
mlx_lm.server ignores `tool_choice` and has no `response_format`, so a free-form local reply often
breaks that schema and the turn ends with "closure judgment unavailable".

The router therefore spots the closure judge by its shape, not its model name: a forced tool whose
parameters hold `satisfied` and `next_action`. Every other call goes unchanged to the agent server
(mlx_lm.server on :8092). The judge call goes to llama-server instead, rewritten as grammar-constrained
JSON (`response_format: json_schema`) built from the forced tool's own parameter schema, with
`memory_use_refs` limited to an empty list (the judge prompt never lists the memory ids it may cite,
so any cited id fails OpenMinion's check). The JSON comes back as the `submit_output` tool call the
caller asked for. Standard library only; no OpenMinion code is changed.

    python -m quorum.judge_router --port 8094 --agent-upstream http://127.0.0.1:8092/v1 \
        --judge-upstream http://127.0.0.1:8093/v1 --judge-model quorum-judge
"""

from __future__ import annotations

import argparse
import copy
import json
import uuid
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

# Optional ClosureJudgment fields the router leaves out of the grammar: shorter replies, same verdict.
_DROPPED_OPTIONAL = ("post_completion_critique",)


def forced_tool_name(body: dict[str, Any]) -> str | None:
    """Name of the one tool the request forces, or None when the call is free-form."""
    tools = [t.get("function") or {} for t in body.get("tools") or []]
    choice = body.get("tool_choice")
    if isinstance(choice, dict):
        name = (choice.get("function") or {}).get("name")
        return name if any(t.get("name") == name for t in tools) else None
    if choice == "required" and len(tools) == 1:
        return tools[0].get("name")
    return None


def judge_tool_name(body: dict[str, Any]) -> str | None:
    """Name of the ClosureJudgment tool (`satisfied` + `next_action` in its schema), or None.

    The first try forces the tool; a structured retry may offer the same lone tool with tool_choice
    "auto" or no tool_choice, so the shape decides, not the choice field."""
    fns = [t.get("function") or {} for t in body.get("tools") or []]
    judged = [fn.get("name") for fn in fns
              if {"satisfied", "next_action"} <= set(((fn.get("parameters") or {}).get("properties") or {}))]
    forced = forced_tool_name(body)
    if forced is not None:
        return forced if forced in judged else None
    return judged[0] if len(fns) == 1 and judged and body.get("tool_choice") != "none" else None


def is_closure_judgment(body: dict[str, Any]) -> bool:
    """True for the closure judge's call, forced or offered as the only tool."""
    return judge_tool_name(body) is not None


def constrain_request(body: dict[str, Any]) -> tuple[dict[str, Any], str | None]:
    """Turn a forced-tool request into a llama-server json_schema request. Returns (body, tool name)."""
    name = judge_tool_name(body) or forced_tool_name(body)
    if name is None:
        return body, None
    fn = next(t["function"] for t in body["tools"] if (t.get("function") or {}).get("name") == name)
    schema = copy.deepcopy(fn.get("parameters") or {"type": "object"})
    props = schema.get("properties") or {}
    if "memory_use_refs" in props:
        props["memory_use_refs"] = {"type": "array", "maxItems": 0}
    for key in _DROPPED_OPTIONAL:
        if key in props and key not in (schema.get("required") or []):
            props.pop(key)
    # Ask for the closing answer and the reason every time; final_answer may still be null.
    schema["required"] = list(dict.fromkeys([*(schema.get("required") or []),
                                             *(k for k in ("reason", "final_answer") if k in props)]))
    out = {k: v for k, v in body.items() if k not in ("tools", "tool_choice")}
    out["response_format"] = {"type": "json_schema", "json_schema": {"name": name, "schema": schema, "strict": True}}
    return out, name


def wrap_reply(resp: dict[str, Any], tool_name: str) -> dict[str, Any]:
    """Put the constrained JSON content back as the forced tool call the caller expects."""
    for choice in resp.get("choices") or []:
        msg = choice.get("message") or {}
        args = (msg.get("content") or "").strip() or "{}"
        choice["message"] = {
            "role": "assistant",
            "content": None,
            "tool_calls": [{"id": f"call_{uuid.uuid4().hex[:12]}", "type": "function",
                            "function": {"name": tool_name, "arguments": args}}],
        }
        choice["finish_reason"] = "tool_calls"
    return resp


class _Handler(BaseHTTPRequestHandler):
    server_version = "QuorumJudgeRouter/1"
    agent_upstream = ""
    judge_upstream = ""
    judge_model = ""

    def log_message(self, fmt: str, *args: Any) -> None:  # one short line per call on stderr
        super().log_message(fmt, *args)

    def _target(self, path: str) -> str:
        suffix = path[len("/v1"):] if path.startswith("/v1") else path
        return suffix

    def _relay(self, url: str, data: bytes | None, method: str) -> None:
        req = urllib.request.Request(url, data=data, method=method,
                                     headers={"Content-Type": self.headers.get("Content-Type", "application/json"),
                                              "Authorization": self.headers.get("Authorization", "")})
        try:
            upstream = urllib.request.urlopen(req, timeout=900)
        except urllib.error.HTTPError as exc:
            upstream = exc
        self.send_response(upstream.status if hasattr(upstream, "status") else upstream.code)
        self.send_header("Content-Type", upstream.headers.get("Content-Type", "application/json"))
        self.end_headers()
        while True:  # streams server-sent events through as they arrive
            chunk = upstream.read1(65536) if hasattr(upstream, "read1") else upstream.read(65536)
            if not chunk:
                break
            self.wfile.write(chunk)
            self.wfile.flush()

    def do_GET(self) -> None:
        self._relay(self.agent_upstream + self._target(self.path), None, "GET")

    def do_POST(self) -> None:
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        try:
            body = json.loads(raw or b"{}")
        except ValueError:
            body = None
        if not isinstance(body, dict) or not (body.get("model") == self.judge_model or is_closure_judgment(body)):
            if b'"next_action"' in raw:  # a judge-like call that still goes to the agent server
                self.log_message("judge-like call to agent: tools=%s tool_choice=%s", len(body.get("tools") or []),
                                 json.dumps(body.get("tool_choice"))[:80] if isinstance(body, dict) else "?")
            self._relay(self.agent_upstream + self._target(self.path), raw, "POST")
            return
        self.log_message("judge call: tool_choice=%s stream=%s max_tokens=%s", json.dumps(body.get("tool_choice"))[:80],
                         body.get("stream"), body.get("max_tokens"))
        new_body, tool_name = constrain_request({**body, "model": self.judge_model})
        if tool_name is None or new_body.get("stream"):
            self._relay(self.judge_upstream + self._target(self.path), json.dumps(new_body).encode(), "POST")
            return
        req = urllib.request.Request(self.judge_upstream + self._target(self.path), data=json.dumps(new_body).encode(),
                                     headers={"Content-Type": "application/json"})
        try:
            resp = json.loads(urllib.request.urlopen(req, timeout=900).read())
            out, status = json.dumps(wrap_reply(resp, tool_name)).encode(), 200
        except urllib.error.HTTPError as exc:
            out, status = exc.read(), exc.code
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8094)
    ap.add_argument("--agent-upstream", default="http://127.0.0.1:8092/v1")
    ap.add_argument("--judge-upstream", default="http://127.0.0.1:8093/v1")
    ap.add_argument("--judge-model", default="quorum-judge")
    a = ap.parse_args(argv)
    handler = type("Handler", (_Handler,), {"agent_upstream": a.agent_upstream.rstrip("/"),
                                            "judge_upstream": a.judge_upstream.rstrip("/"),
                                            "judge_model": a.judge_model})
    ThreadingHTTPServer((a.host, a.port), handler).serve_forever()


if __name__ == "__main__":
    main()
