"""Workbench colours come from BRAND.lock only; FALLBACK uses the locked status-fallback token per theme."""

from __future__ import annotations

import json
import re
from pathlib import Path

import quorum.workbench as wb
from test_a_sdk import _run
from test_quorum import _CortensorContractHandler, _start_server


def _block(html: str, selector: str) -> str:
    return re.search(re.escape(selector) + r" \{(.*?)\}", html, re.S).group(1)


def test_a_workbench_uses_brand_lock_tokens(tmp_path: Path) -> None:
    lock = json.loads((Path(__file__).resolve().parents[1] / "BRAND.lock").read_text(encoding="utf-8"))
    srv, router_url = _start_server(_CortensorContractHandler)
    try:
        _run(tmp_path, router_url, run_sdk_turn=False)
    finally:
        srv.shutdown()
        srv.server_close()
    html = (tmp_path / "workbench.html").read_text(encoding="utf-8")
    light = _block(html, ':root, [data-theme="light"]')
    dark = _block(html, '[data-theme="dark"]')
    for name, value in lock["light"].items():
        assert f"--{name}: {value};" in light
    for name, value in lock["dark"].items():
        assert f"--{name}: {value};" in dark
    assert "--status-fallback: #DF97E1;" in dark
    assert "chart-fallback" not in html
    source = Path(wb.__file__).read_text(encoding="utf-8")
    assert not re.search(r"#[0-9A-Fa-f]{6}|rgba?\(", source), "colour literal outside BRAND.lock"
