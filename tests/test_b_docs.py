"""Docs stay consistent: finding numbers, tracker search, doctor setup, links."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BB = ROOT / "BUILDING_BLOCKS_TESTED.md"
UP = ROOT / "docs" / "UPSTREAM_ISSUE_AND_FIX.md"
LINKED_DOCS = [ROOT / "README.md", ROOT / "STATUS.md", BB, ROOT / "WHAT_WE_LEARNED.md", UP]


def _finding_symbols(path: Path) -> dict[int, str]:
    """Map finding number -> first backticked symbol in its heading."""
    out = {}
    for m in re.finditer(r"^### Finding (\d)\s*[—:-]\s*`([^`]+)`", path.read_text(), re.M):
        out[int(m.group(1))] = m.group(2)
    return out


def test_finding_numbers_match_between_findings_file_and_upstream_doc() -> None:
    bb, up = _finding_symbols(BB), _finding_symbols(UP)
    assert sorted(bb) == [2, 3, 4, 5]  # Finding 1 withdrawn: by design
    assert bb == up


def test_every_finding_has_tracker_search_row_and_diff() -> None:
    text = BB.read_text()
    section = text.split("### Why each finding is new: full-tracker search")[1].split("\n---")[0]
    for n in range(2, 6):
        row = re.search(rf"^\| \*\*{n}\*\* .*$", section, re.M)
        assert row, f"no search row for finding {n}"
        assert re.search(r"\(\d+\)", row.group(0)), f"finding {n} row lacks hit counts"
        assert "#" in row.group(0), f"finding {n} row lacks nearest issue"
    up = UP.read_text()
    for n in range(2, 6):
        body = up.split(f"### Finding {n}:")[1].split("### Finding")[0]
        assert "```diff" in body and f"PASS F{n}" in body, f"finding {n} lacks diff or proof"


def test_repro_k_filters_match_real_tests() -> None:
    names = re.findall(r"^def (test_\w+)", (ROOT / "tests" / "test_sdk_findings.py").read_text(), re.M)
    for k in re.findall(r"test_sdk_findings\.py -k (\w+)", UP.read_text()):
        assert any(k in name for name in names), k


def test_doctor_command_sets_local_api_key_and_m1_model() -> None:
    for doc in ("README.md", "STATUS.md"):
        text = (ROOT / doc).read_text()
        assert "export QUORUM_LOCAL_API_KEY=" in text, doc
        assert "doctor --check-turn" in text, doc
    readme = (ROOT / "README.md").read_text()
    assert "mlx-community/Qwen2.5-VL-7B-Instruct-8bit" in readme


def test_relative_links_resolve() -> None:
    missing = []
    for doc in LINKED_DOCS:
        for target in re.findall(r"\]\(([^)\s]+)\)", doc.read_text()):
            if re.match(r"[a-z]+:", target) or target.startswith("#"):
                continue
            path = target.split("#")[0]
            if path and not (doc.parent / path).exists():
                missing.append(f"{doc.name}: {target}")
    assert not missing, missing
