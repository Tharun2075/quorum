"""Docs numbers come from evidence and code; scripts/gen_docs.py is the one source."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ["README.md", "STATUS.md", "BUILDING_BLOCKS_TESTED.md", "docs/index.html"]
sys.path.insert(0, str(ROOT / "scripts"))

import gen_docs  # noqa: E402


def _suite_count() -> str:
    text = (ROOT / "evidence/verify_run.txt").read_text()
    m = re.search(r"(\d+) passed", text)
    assert m, "evidence/verify_run.txt has no 'N passed' line; run scripts/verify.sh"
    return m.group(1)


def test_docs_match_generator() -> None:
    r = subprocess.run([sys.executable, str(ROOT / "scripts/gen_docs.py"), "--check"],
                       cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, "docs drifted; run python scripts/gen_docs.py\n" + r.stdout[-2000:]


def test_sdk_line_ranges_contain_their_symbols() -> None:
    assert gen_docs.check_ranges(gen_docs.sdk_ranges()) == []


def test_readme_has_no_stray_table_rows() -> None:
    lines = (ROOT / "README.md").read_text().splitlines()
    assert not [ln for ln in lines if ln.startswith("---|")]


def test_test_counts_equal_last_verify_run() -> None:
    n = _suite_count()
    for rel in ["README.md", "STATUS.md"]:
        text = (ROOT / rel).read_text()
        found = re.findall(r"\b(\d+) passed\b", text) + re.findall(r"full suite is now (\d+) tests", text)
        assert found, rel
        assert set(found) == {n}, f"{rel}: {found} vs verify_run {n}"


def test_session_ids_are_real_runs() -> None:
    known = set()
    for p in ROOT.glob("evidence/**/digest.json"):
        known.add(json.loads(p.read_text()).get("session_id"))
    for rel in DOCS:
        for sid in set(re.findall(r"quorum-[0-9a-f]{10}\b", (ROOT / rel).read_text())):
            assert sid in known, f"{rel}: {sid} not in evidence"
