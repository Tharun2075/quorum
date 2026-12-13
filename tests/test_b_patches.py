"""Fix 2: the shipped patch fixes all four SDK findings on a temp copy of openminion 0.1.26."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_apply_patches_fixes_all_four_findings() -> None:
    script = ROOT / "scripts" / "apply_patches.py"
    assert script.exists(), "scripts/apply_patches.py is missing"
    run = subprocess.run([sys.executable, str(script)], capture_output=True, text=True, timeout=120)
    assert run.returncode == 0, run.stdout[-2000:] + run.stderr[-2000:]
    for n in range(2, 6):
        assert f"PASS F{n} " in run.stdout, f"finding {n} not proven fixed"
    assert "FAIL" not in run.stdout


def test_patch_has_a_hunk_for_every_finding() -> None:
    patch = (ROOT / "docs" / "patches" / "openminion-0.1.26-fixes.patch").read_text()
    assert "+    session_id: int = 0" not in patch  # F4 keeps the default 1 (maintainer, #1133)
    for marker in (
        '+            normalized = normalized[: -len("/api/v2")] + "/v1"',  # F2 chat URL
        "+        effective_timeout = self.timeout_s if timeout_s is None else timeout_s",  # F3
        "+    session_id_explicit: bool = field(default=False, compare=False, repr=False)",  # F4
        '+    def __enter__(self) -> "APIRuntime":',  # F5
    ):
        assert marker in patch, marker
