"""The judge router forces the closure judge's JSON shape and leaves every other call alone;
cluster claims cover every fetched issue, not just the first five of each cluster."""

from __future__ import annotations

import json

from quorum.agent import _build_claim_tasks
from quorum.github_issues import cluster_issues, fetch_issues
from quorum.judge_router import (constrain_request, forced_tool_name, is_closure_judgment, trailer_only,
                                 with_answer_note, wrap_reply)

_PARAMS = {
    "type": "object",
    "required": ["satisfied", "next_action"],
    "properties": {
        "satisfied": {"type": "boolean"},
        "reason": {"type": "string"},
        "next_action": {"type": "string", "enum": ["close", "continue"]},
        "final_answer": {"type": ["string", "null"]},
        "memory_use_refs": {"type": "array", "items": {"type": "string"}},
        "post_completion_critique": {"type": "object"},
    },
}


def _judge_body() -> dict:
    return {"model": "quorum-judge", "max_tokens": 1200, "messages": [{"role": "user", "content": "judge"}],
            "tools": [{"type": "function", "function": {"name": "submit_output", "parameters": _PARAMS}}],
            "tool_choice": {"type": "function", "function": {"name": "submit_output"}}}


def test_forced_tool_becomes_json_schema_with_empty_refs():
    body, name = constrain_request(_judge_body())
    assert name == "submit_output" and "tools" not in body and "tool_choice" not in body
    schema = body["response_format"]["json_schema"]["schema"]
    assert schema["properties"]["memory_use_refs"] == {"type": "array", "maxItems": 0}
    assert "post_completion_critique" not in schema["properties"]
    assert set(schema["required"]) == {"satisfied", "next_action", "reason", "final_answer"}
    assert _PARAMS["properties"]["memory_use_refs"]["items"] == {"type": "string"}  # caller's schema untouched


def test_free_form_call_passes_unchanged():
    plain = {"model": "quorum-judge", "messages": []}
    assert constrain_request(plain) == (plain, None)
    assert forced_tool_name({"tools": [], "tool_choice": {"type": "function", "function": {"name": "x"}}}) is None


def test_judge_is_found_by_schema_under_the_agent_model_name():
    # OpenMinion's provider bridge sends the reflect call under the agent model, so the shape decides.
    body = {**_judge_body(), "model": "mlx-community/Qwen3-8B-4bit"}
    assert is_closure_judgment(body)
    other = {**body, "tools": [{"type": "function", "function": {"name": "submit_output", "parameters": {
        "type": "object", "properties": {"summary": {"type": "string"}}}}}]}
    assert not is_closure_judgment(other) and not is_closure_judgment({"model": "x", "messages": []})


def test_reply_comes_back_as_the_forced_tool_call():
    args = json.dumps({"satisfied": True, "next_action": "close", "reason": "ok", "final_answer": "done",
                       "memory_use_refs": []})
    resp = wrap_reply({"choices": [{"message": {"role": "assistant", "content": args}, "finish_reason": "stop"}]},
                      "submit_output")
    choice = resp["choices"][0]
    call = choice["message"]["tool_calls"][0]["function"]
    assert choice["finish_reason"] == "tool_calls" and call["name"] == "submit_output"
    assert json.loads(call["arguments"])["next_action"] == "close"


def test_cluster_claims_cover_every_fetched_issue():
    issues, _ = fetch_issues(repo="openminion/openminion", limit=30, offline=True)
    clusters = cluster_issues(issues)
    tasks = _build_claim_tasks(clusters)
    covered = {n for t in tasks for n in t["issue_numbers"]}
    assert covered == {i.number for items in clusters.values() for i in items}
    for name, items in clusters.items():
        ids = [t["claim_id"] for t in tasks if t["cluster_name"] == name and t["claim_id"].startswith("cluster-")]
        assert ids[0] == f"cluster-{name}" and len(ids) == -(-len(items) // 5)


def test_retry_offering_the_judge_tool_unforced_is_still_routed():
    # A structured retry may send the lone ClosureJudgment tool with tool_choice "auto" or none at all.
    for choice in ("auto", None):
        body = {**_judge_body(), "model": "mlx-community/Qwen3-8B-4bit", "tool_choice": choice}
        assert is_closure_judgment(body) and constrain_request(body)[1] == "submit_output"
    extra = {"type": "function", "function": {"name": "other", "parameters": {"type": "object"}}}
    assert not is_closure_judgment({**_judge_body(), "tool_choice": "auto", "tools": [*_judge_body()["tools"], extra]})
    assert not is_closure_judgment({**_judge_body(), "tool_choice": "none"})


_TRAILER = '<finalization_status>{"status":"final_answer","reason":"done"}</finalization_status>'


def _reply(content, tool_calls=None):
    return {"choices": [{"message": {"role": "assistant", "content": content, "tool_calls": tool_calls}}]}


def test_trailer_only_reply_is_spotted():
    # The coordinator reply seen 18 times in the HOLES-RUN2 capture: the trailer and nothing else.
    assert trailer_only(_reply(_TRAILER))
    assert trailer_only(_reply("\n  " + _TRAILER + "\n"))


def test_reply_with_text_or_tool_call_is_left_alone():
    assert not trailer_only(_reply("Cluster cli_and_doctor: 4 issues, doctor fails on a missing key.\n" + _TRAILER))
    assert not trailer_only(_reply("plain answer"))
    assert not trailer_only(_reply(_TRAILER, [{"id": "c1", "type": "function",
                                               "function": {"name": "x", "arguments": "{}"}}]))
    assert not trailer_only(_reply(""))
    assert not trailer_only({"choices": []})


def test_answer_note_appends_the_reply_and_keeps_the_request():
    body = {"model": "m", "tools": [{"type": "function", "function": {"name": "t"}}], "tool_choice": "auto",
            "messages": [{"role": "user", "content": "go"}]}
    out = with_answer_note(body, _reply(_TRAILER))
    assert out["tools"] == body["tools"] and out["tool_choice"] == "auto" and out["model"] == "m"
    assert [m["role"] for m in out["messages"]] == ["user", "assistant", "user"]
    assert out["messages"][1]["content"] == _TRAILER
    assert "answer text first" in out["messages"][2]["content"]
    assert len(body["messages"]) == 1  # the caller's request is not changed in place
