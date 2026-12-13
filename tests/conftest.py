"""Shared test setup."""
from __future__ import annotations

from typing import Any

import pytest

from quorum.cortensor_adapter import CortensorConsensusClient


@pytest.fixture(autouse=True)
def _no_live_triage_retry(monkeypatch: pytest.MonkeyPatch) -> None:
    """Tests never reach a real local model through the triage retry.

    Without this, the retry calls the default miner on 127.0.0.1:8082 and waits on a live model
    when one is running. The retry records an error instead, as it does when no miner answers,
    and the run keeps the honest "no grounded action" note.
    """

    def _offline_retry(self: CortensorConsensusClient, *, cluster_name: str, **_: Any) -> dict[str, Any]:
        return {"cluster": cluster_name, "prompt": "", "next_action": "", "model": "",
                "error": "tests do not call a live model"}

    monkeypatch.setattr(CortensorConsensusClient, "retry_grounded_action", _offline_retry)
