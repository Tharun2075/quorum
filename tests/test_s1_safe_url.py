"""S1: no credentials or response bodies in published URLs and error text."""

from __future__ import annotations

from http.server import BaseHTTPRequestHandler

import pytest

from openminion import ProviderError
from quorum.cortensor_adapter import AdapterConfig, CortensorConsensusClient, _safe_url
from test_quorum import _start_server

SECRET_BODY = "SECRET-BODY-token=abc123"


class _LeakyErrorHandler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:  # noqa: N802
        n = int(self.headers.get("Content-Length") or 0)
        self.rfile.read(n)
        code = 500 if self.path.startswith("/api/v3") else 422
        data = SECRET_BODY.encode()
        self.send_response(code)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args: object) -> None:
        pass


def test_safe_url_drops_userinfo_query_and_fragment() -> None:
    assert _safe_url("https://alice:hunter2@router.example:8443/api/v3?key=k#f") == "https://router.example:8443/api/v3"
    assert _safe_url("http://token@127.0.0.1:8082/v1") == "http://127.0.0.1:8082/v1"
    assert _safe_url("http://127.0.0.1:8082/v1") == "http://127.0.0.1:8082/v1"


@pytest.mark.parametrize("call", ["delegate", "local"])
def test_error_text_has_no_body_or_credentials(call: str) -> None:
    srv, url = _start_server(_LeakyErrorHandler)
    try:
        authed = url.replace("http://", "http://alice:hunter2@")
        miner = {"base_url": authed + "/v1", "model": "m", "api_key": "k"}
        cfg = AdapterConfig(router_url=authed, local_miners=[miner], timeout_s=3.0)
        client = CortensorConsensusClient(cfg)
        with pytest.raises(ProviderError) as err:
            if call == "delegate":
                client._call_cortensor_delegate_once(prompt="p", call_index=1, miner_slot=1, timeout_s=3.0)
            else:
                client._call_local_fallback_once(prompt="p", call_index=1, miner_slot=1, timeout_s=3.0)
    finally:
        srv.shutdown()
        srv.server_close()
    text = str(err.value)
    assert SECRET_BODY not in text and "hunter2" not in text and "alice" not in text
