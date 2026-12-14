"""Fix 4: BRAND.lock carries status-fallback and the lock-driven checker covers every video card."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_lock_has_distinct_status_fallback_per_theme() -> None:
    lock = json.loads((ROOT / "BRAND.lock").read_text(encoding="utf-8"))
    light = lock["light"]["status-fallback"]
    dark = lock["dark"]["status-fallback"]
    assert light.startswith("#") and dark.startswith("#")
    assert light.upper() != dark.upper()


def test_check_project_branding_passes_and_covers_v6_card(tmp_path: Path) -> None:
    out = tmp_path / "brand.json"
    run = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_project_branding.py"), "--out", str(out)],
        capture_output=True,
        text=True,
    )
    assert run.returncode == 0, run.stdout + run.stderr
    report = json.loads(out.read_text(encoding="utf-8"))
    assert report["ok"] and report["source"] == "BRAND.lock"
    assert "video/cards/title-card-v6.html" in report["checked_files"]
    assert "docs/index.html" in report["checked_files"]


def test_index_page_uses_status_fallback_token() -> None:
    page = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
    assert "--status-fallback" in page and "--chart-fallback" not in page


def test_stand_in_vocabulary_has_no_retired_terms() -> None:
    """One name per concept: stand-in votes, the parent-direct handoff fallback, and \"miner\" (never \"stand-in model\") for local voters."""
    banned = ("FALLBACK:", "local-fb-", "handoff.fallback_direct", "local-standin", "stand-in model")
    roots = [ROOT / "src", ROOT / "scripts", ROOT / "README.md", ROOT / "STATUS.md", ROOT / "docs" / "index.html"]
    hits = []
    for root in roots:
        files = [root] if root.is_file() else [p for p in root.rglob("*") if p.suffix in {".py", ".md", ".html"}]
        for path in files:
            # gen_docs.py maps the retired event and miner-id names of older recorded runs; those mappings are the one allowed use.
            lines = [ln for ln in path.read_text(encoding="utf-8").splitlines() if "_LEGACY_" not in ln and "Recorded runs before" not in ln]
            hits += [f"{path.relative_to(ROOT)}: {term}" for term in banned if any(term in ln for ln in lines)]
    assert not hits, hits
