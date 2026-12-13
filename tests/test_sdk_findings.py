"""Minimal, deterministic reproductions for OpenMinion 0.1.26 SDK findings."""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import MagicMock

from openminion.base.config import OpenMinionConfig
from openminion.modules.llm.providers.cortensor.adapter import CortensorProvider
from openminion.modules.llm.providers.cortensor.config import resolve_cortensor_runtime_config
from openminion.modules.llm.schemas import LLMRequest, Message
from openminion.services.health.probes import probe_provider_session
from openminion.services.runtime.ingress.types import RuntimeTurnHandle


def test_finding_cortensor_base_url_forces_v1_to_v2_rewrite() -> None:
    """CortensorProvider._normalize_cortensor_base_url() unconditionally rewrites /api/v1 -> /api/v2."""
    provider = CortensorProvider()
    v1_delegate = "https://router.example.org/api/v1/delegate"
    normalized = provider._normalize_cortensor_base_url(v1_delegate)
    # Finding: caller cannot keep /api/v1/ path when targeting v1 router endpoints
    assert normalized == "https://router.example.org/api/v2/delegate"


def test_finding_cortensor_max_tokens_floored_at_4096_cites_issue_1010() -> None:
    """Confirms CortensorProvider._resolve_max_tokens() 4096 floor on 0.1.26 (already tracked in openminion#1010 / PR #1014)."""
    provider = CortensorProvider()
    req = LLMRequest(
        provider="cortensor",
        model="gpt-oss-20b",
        messages=[Message(role="user", content="Reply OK")],
        max_output_tokens=64,
    )
    resolved = provider._resolve_max_tokens(request=req, config={"max_tokens": 128})
    # Cross-reference only (not claimed as a novel Quorum finding): openminion#1010 / PR #1014
    assert resolved == 4096


def test_finding_probe_provider_session_ignores_env_overrides_cites_1028() -> None:
    """Confirms probe_provider_session() ignores env overrides on 0.1.26 (cross-reference only: openminion#1028 / PR #1033)."""
    cfg = OpenMinionConfig()
    cfg.providers.cortensor.session_id = 0
    cfg.providers.cortensor.api_mode = "cortensor_completion"

    env = {"CORTENSOR_SESSION_ID": "77", "CORTENSOR_API_MODE": "cortensor_completion"}
    runtime_cfg = resolve_cortensor_runtime_config(cfg, env=env)
    assert runtime_cfg.session_id == 77

    # Cross-reference only (excluded from novel count): openminion#1028 / PR #1033
    probe = probe_provider_session(cfg, "cortensor")
    assert probe is not None
    assert probe.status == "fail"


def test_finding_runtime_turn_handle_stream_ignores_default_timeout_s() -> None:
    """RuntimeTurnHandle.result() uses self.timeout_s when timeout_s=None, but stream() passes None."""
    mock_handle = MagicMock()
    mock_handle.result.return_value = "ok"
    mock_handle.stream.return_value = iter([])

    turn_handle = RuntimeTurnHandle(
        request=SimpleNamespace(),  # type: ignore[arg-type]
        handle=mock_handle,
        timeout_s=15.0,
    )
    turn_handle.result()
    list(turn_handle.stream())

    mock_handle.result.assert_called_once_with(timeout_s=15.0)
    # Finding: stream() passes timeout_s=None instead of self.timeout_s
    mock_handle.stream.assert_called_once_with(timeout_s=None)


def test_finding_api_runtime_lacks_context_manager_protocol() -> None:
    """APIRuntime exposes close() (runtime.py:171) but lacks __enter__/__exit__ unlike Agent."""
    from openminion import APIRuntime, Agent

    assert hasattr(Agent, "__enter__") and hasattr(Agent, "__exit__")
    assert hasattr(APIRuntime, "close")
    assert not hasattr(APIRuntime, "__enter__")
    assert not hasattr(APIRuntime, "__exit__")


def test_finding_cortensor_default_session_id_1_false_passes_probe() -> None:
    """CortensorProviderConfig defaults session_id=1 (providers.py:109), so unconfigured configs pass session probe."""
    cfg = OpenMinionConfig()
    # Unconfigured OpenMinionConfig defaults session_id=1 + completions URL
    assert cfg.providers.cortensor.session_id == 1
    probe = probe_provider_session(cfg, "cortensor")
    assert probe is not None
    # Finding: probe reports "ok" ("session ids are configured (1)") despite no user session configured
    assert probe.status == "ok"


def test_finding_cortensor_openai_chat_url_retains_api_v2_prefix() -> None:
    """_resolve_openai_chat_url() appends /chat/completions onto /api/v2 instead of OpenAI /v1/chat/completions."""
    provider = CortensorProvider()
    default_completions = "http://127.0.0.1:8080/api/v2/completions"
    chat_url = provider._resolve_openai_chat_url(default_completions)
    # Finding: emits /api/v2/chat/completions instead of /v1/chat/completions
    assert chat_url == "http://127.0.0.1:8080/api/v2/chat/completions"
