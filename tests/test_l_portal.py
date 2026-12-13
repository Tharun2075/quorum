"""Offline tests for the Cortensor Portal backend (fake Portal, no network)."""

from __future__ import annotations

import json

import httpx
import pytest

from quorum import cortensor_adapter as ca
from quorum.cortensor_adapter import AdapterConfig, CortensorConsensusClient
from quorum.models import MinerVote

FAKE_KEY = "fake-portal-key-0123456789"
ANSWER = json.dumps({
    "label": "memory_and_runtime",
    "issues": [12],
    "summary": "Issue #12 reports the scheduler drops queued turns after a restart.",
})
_RealClient = httpx.Client


def _install_fake_portal(monkeypatch, behaviour):
    """behaviour(model) -> 'ok' | 'timeout' | '429' | 'empty' | <answer text>."""
    seen = []

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["authorization"] == f"Bearer {FAKE_KEY}"
        body = json.loads(request.content)
        model = body["model"]
        seen.append(model)
        mode = behaviour(model)
        if mode == "timeout":
            raise httpx.ReadTimeout("fake timeout", request=request)
        if mode == "429":
            return httpx.Response(429, headers={"x-request-id": f"gw-429-{model}"},
                                  json={"error": "rate limited"})
        if mode == "empty":
            # A thinking model that spent max_tokens on reasoning: empty content, finish=length.
            choice = {"finish_reason": "length",
                      "message": {"role": "assistant", "content": "", "reasoning": "Thinking Process..."}}
        else:
            choice = {"finish_reason": "stop",
                      "message": {"role": "assistant", "content": ANSWER if mode == "ok" else mode}}
        return httpx.Response(
            200,
            headers={"x-request-id": f"gw-{model}-1"},
            json={
                "id": "chatcmpl-1",
                "choices": [choice],
                "usage": {"prompt_tokens": 50, "completion_tokens": 20, "total_tokens": 70},
            },
        )

    def factory(*args, **kwargs):
        kwargs["transport"] = httpx.MockTransport(handler)
        return _RealClient(*args, **kwargs)

    monkeypatch.setattr(ca.httpx, "Client", factory)

    def fake_local(self, *, prompt, call_index, miner_slot, timeout_s, temperature=0.15):
        return MinerVote(
            miner_id=f"local-m{miner_slot}",
            model="mlx-community/Qwen3-8B-4bit",
            output=ANSWER,
            normalized_output=ca.normalize_text(ANSWER),
            request_id=f"local-{call_index}-{miner_slot}",
            latency_ms=5.0,
            source="local_fallback",
            is_fallback=True,
        )

    monkeypatch.setattr(CortensorConsensusClient, "_call_local_fallback_once", fake_local)
    return seen


def _client(tmp_path, monkeypatch):
    monkeypatch.setenv("CORTENSOR_PORTAL_API_KEY", FAKE_KEY)
    cfg = AdapterConfig.from_env(miners=3, backend="portal")
    cfg.portal_log_path = str(tmp_path / "portal_calls.jsonl")
    return CortensorConsensusClient(cfg), cfg


def _run(client):
    return client.run_consensus_call(
        call_index=1, claim_id="c1", cluster_name="scheduler", issue_numbers=[12],
        prompt="Summarize issue #12.",
    )


def test_backend_env_and_validation(monkeypatch):
    monkeypatch.setenv("QUORUM_BACKEND", "portal")
    cfg = AdapterConfig.from_env()
    assert cfg.backend == "portal" and cfg.prefer_cortensor
    assert cfg.portal_models == ["oss-20b", "qwen", "gemma4"]
    with pytest.raises(ValueError):
        AdapterConfig.from_env(backend="bogus")


def test_portal_happy_path_three_distinct_models(tmp_path, monkeypatch):
    seen = _install_fake_portal(monkeypatch, lambda m: "ok")
    client, _ = _client(tmp_path, monkeypatch)
    rec = _run(client)
    assert sorted(seen) == ["gemma4", "oss-20b", "qwen"]
    assert rec.status == "VERIFIED"
    assert all(v.source == "cortensor_portal" and not v.is_fallback for v in rec.miners)
    assert sorted(v.request_id for v in rec.miners) == ["gw-gemma4-1", "gw-oss-20b-1", "gw-qwen-1"]
    assert rec.replay_inputs["portal_votes"] == 3
    lines = (tmp_path / "portal_calls.jsonl").read_text().splitlines()
    assert len(lines) == 3 and all(json.loads(x)["usage"]["total_tokens"] == 70 for x in lines)


def test_portal_timeout_slot_falls_back_labelled(tmp_path, monkeypatch):
    _install_fake_portal(monkeypatch, lambda m: "timeout" if m == "qwen" else "ok")
    client, _ = _client(tmp_path, monkeypatch)
    rec = _run(client)
    fb = [v for v in rec.miners if v.is_fallback]
    assert len(fb) == 1 and fb[0].miner_id.startswith("FALLBACK")
    assert "qwen" in fb[0].fallback_reason and "timed out" in fb[0].fallback_reason
    assert rec.status == "FALLBACK" and rec.agreement_score == 1.0
    assert sum(v.source == "cortensor_portal" for v in rec.miners) == 2


def test_portal_breaker_skips_model_after_two_timeouts(tmp_path, monkeypatch):
    seen = _install_fake_portal(monkeypatch, lambda m: "timeout" if m == "qwen" else "ok")
    client, _ = _client(tmp_path, monkeypatch)
    for _ in range(3):
        _run(client)
    assert seen.count("qwen") == 2


def test_portal_429_falls_back(tmp_path, monkeypatch):
    _install_fake_portal(monkeypatch, lambda m: "429")
    client, _ = _client(tmp_path, monkeypatch)
    rec = _run(client)
    assert all(v.is_fallback and v.miner_id.startswith("FALLBACK") for v in rec.miners)
    assert all("429" in v.fallback_reason for v in rec.miners)
    assert rec.status == "FALLBACK"


def test_portal_key_never_written(tmp_path, monkeypatch, capsys):
    _install_fake_portal(monkeypatch, lambda m: {"qwen": "429", "gemma4": "timeout"}.get(m, "ok"))
    client, _ = _client(tmp_path, monkeypatch)
    rec = _run(client)
    probe = client.probe_portal()
    blob = rec.model_dump_json() + json.dumps(probe) + (tmp_path / "portal_calls.jsonl").read_text()
    blob += capsys.readouterr().out
    assert FAKE_KEY not in blob
    assert probe["ok"] is False or probe["status"] == 200


def test_portal_probe_without_key(monkeypatch):
    monkeypatch.delenv("CORTENSOR_PORTAL_API_KEY", raising=False)
    client = CortensorConsensusClient(AdapterConfig.from_env(backend="portal"))
    assert client.probe_portal()["status"] == "no_key"


def _decision(label, issues, summary):
    return json.dumps({"label": label, "issues": issues, "summary": summary})


def test_same_decision_different_wording_agrees(tmp_path, monkeypatch):
    wording = {
        "oss-20b": _decision("memory_and_runtime", [12], "#12: scheduler loses queued turns on restart."),
        "qwen": "```json\n" + _decision("Memory and Runtime", ["#12"], "After a restart the runtime scheduler "
                 "silently discards every turn that was still queued, as reported in issue #12.") + "\n```",
        "gemma4": _decision("memory_and_runtime", [12], "Queued turns vanish when the scheduler restarts (#12)."),
    }
    _install_fake_portal(monkeypatch, lambda m: wording[m])
    client, _ = _client(tmp_path, monkeypatch)
    rec = _run(client)
    assert rec.status == "VERIFIED" and rec.agreement_score == 1.0 and not rec.retried
    assert rec.agreed_text and "{" not in rec.agreed_text


def test_different_label_splits():
    def vote(i, label):
        text = _decision(label, [12], "Issue #12 reports the scheduler drops queued turns after a restart.")
        return MinerVote(miner_id=f"m{i}", model="x", output=text, normalized_output=ca.normalize_text(text),
                         request_id=f"r{i}", latency_ms=1.0, source="cortensor_portal")
    ev = ca.score_miner_votes([vote(1, "memory_and_runtime"), vote(2, "cli_and_doctor"),
                               vote(3, "config_and_storage")])
    assert ev.is_split and ev.agreement_score < 0.67
    ev2 = ca.score_miner_votes([vote(1, "memory_and_runtime"), vote(2, "memory_and_runtime"),
                                vote(3, "cli_and_doctor")])
    # 2-of-3 with one hard dissent is still below 0.67 (same formula as before): split, dissent named.
    assert ev2.is_split and ev2.dissenting_indices == (2,) and "cli_and_doctor" in ev2.disagreement_reason


def test_issue_set_mismatch_still_splits():
    a = _decision("memory_and_runtime", [12, 13], "Issues #12 and #13 drop queued turns.")
    b = _decision("memory_and_runtime", [12, 13, 14], "Issues #12-#14 drop queued turns.")
    votes = [MinerVote(miner_id=f"m{i}", model="x", output=t, normalized_output="", request_id=f"r{i}",
                       latency_ms=1.0, source="cortensor_portal") for i, t in enumerate([a, a, b])]
    ev = ca.score_miner_votes(votes)
    assert ev.is_split and "issue" in ev.disagreement_reason


def test_empty_thinking_answer_is_failed_slot_not_dissent(tmp_path, monkeypatch):
    _install_fake_portal(monkeypatch, lambda m: "empty" if m == "gemma4" else "ok")
    client, _ = _client(tmp_path, monkeypatch)
    rec = _run(client)
    assert all("choices" not in v.output for v in rec.miners)
    fb = [v for v in rec.miners if v.is_fallback]
    assert len(fb) == 1 and "gemma4" in fb[0].fallback_reason and "empty" in fb[0].fallback_reason
    assert rec.status == "FALLBACK" and not rec.retried
    log = [json.loads(x) for x in (tmp_path / "portal_calls.jsonl").read_text().splitlines()]
    assert any(e["model"] == "gemma4" and e["outcome"] == "empty" for e in log)


def test_prose_answer_is_failed_slot(tmp_path, monkeypatch):
    _install_fake_portal(monkeypatch, lambda m: "Issue #12 is about the scheduler." if m == "qwen" else "ok")
    client, _ = _client(tmp_path, monkeypatch)
    rec = _run(client)
    assert rec.status == "FALLBACK"
    assert [v.miner_id for v in rec.miners if v.is_fallback] == ["FALLBACK-m2"]


def test_injected_call7_splits_retries_denied(tmp_path, monkeypatch):
    _install_fake_portal(monkeypatch, lambda m: "ok")
    client, cfg = _client(tmp_path, monkeypatch)
    cfg.inject_split_call = 7
    asked = []

    def deny(draft):
        asked.append(draft)
        return "deny", "appr-7"

    rec = client.run_consensus_call(
        call_index=7, claim_id="c7", cluster_name="scheduler", issue_numbers=[12],
        prompt="Summarize issue #12.", approval_callback=deny,
    )
    assert rec.retried and len(asked) == 1
    assert rec.status == "UNVERIFIED" and rec.approval_decision == "deny"
    assert rec.agreement_score < 0.67
    assert sum(v.source == "injected_fault" for v in rec.miners) == 2
    assert "split" in (rec.disagreement_reason or "")


def test_decision_rejects_summary_citing_undecided_issue_and_huge_ids():
    assert ca.parse_decision(_decision("memory_and_runtime", [12], "Issue #12 drops turns.")) is not None
    assert ca.parse_decision(_decision("memory_and_runtime", [12], "Issue #99 drops turns.")) is None
    assert ca.parse_decision(_decision("memory_and_runtime", ["9" * 5000], "x")) is None
