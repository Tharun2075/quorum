"""A hand edit that makes a doc disagree with the evidence must fail `gen_docs.py --check`."""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP = shutil.ignore_patterns(".git", ".venv", "__pycache__", ".pytest_cache", "*.egg-info")


def _check(root: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(root / "scripts/gen_docs.py"), "--check"],
                          cwd=root, capture_output=True, text=True)


def _copy(tmp_path: Path) -> Path:
    dst = tmp_path / "repo"
    shutil.copytree(ROOT, dst, ignore=SKIP)
    return dst


def test_status_headline_edit_fails_check(tmp_path: Path) -> None:
    root = _copy(tmp_path)
    assert _check(root).returncode == 0
    status = root / "STATUS.md"
    text = status.read_text()
    edited, n = re.subn(r"Completed `(\d+)/", lambda m: f"Completed `{int(m.group(1)) + 1}/", text, count=1)
    assert n == 1
    status.write_text(edited)
    r = _check(root)
    assert r.returncode == 1 and "DRIFT" in r.stdout


def test_readme_body_cap_edit_fails_check(tmp_path: Path) -> None:
    root = _copy(tmp_path)
    readme = root / "README.md"
    edited, n = re.subn(r"Issue bodies truncated \(`\d+` chars\)", "Issue bodies truncated (`600` chars)", readme.read_text())
    assert n == 1
    cap = re.search(r"^ISSUE_BODY_CAP = (\d+)", (root / "src/quorum/consensus.py").read_text(), re.M).group(1)
    assert cap != "600"
    readme.write_text(edited)
    assert _check(root).returncode == 1


def _drift(tmp_path: Path, rel: str, pattern: str, repl) -> None:
    root = _copy(tmp_path)
    assert _check(root).returncode == 0
    path = root / rel
    edited, n = re.subn(pattern, repl, path.read_text(), count=1)
    assert n == 1, f"pattern not found in {rel}"
    path.write_text(edited)
    r = _check(root)
    assert r.returncode == 1 and "DRIFT" in r.stdout


def test_index_html_session_header_edit_fails_check(tmp_path: Path) -> None:
    _drift(tmp_path, "docs/index.html", r'(Session <span class="mono">)[^<]+', r"\1quorum-0000000000")


def test_index_html_metric_edit_fails_check(tmp_path: Path) -> None:
    _drift(tmp_path, "docs/index.html", r'(Claims Processed</div>\s*<div class="metric-val">)\d+',
           lambda m: m.group(1) + "99")


def test_status_clean_clone_line_edit_fails_check(tmp_path: Path) -> None:
    _drift(tmp_path, "STATUS.md", r"(\d+) tests \(the suite on that date\) all passed, exit",
           lambda m: f"{int(m.group(1)) + 1} tests (the suite on that date) all passed, exit")


def test_status_waiting_on_edit_fails_check(tmp_path: Path) -> None:
    _drift(tmp_path, "STATUS.md", r"(\(`)(\d+)(` `handoff\.dispatched` in `)[^`]+", r"\g<1>\2\g<3>quorum-0000000000")


def test_tworun_readme_edit_fails_check(tmp_path: Path) -> None:
    _drift(tmp_path, "evidence/live-local-tworun/README.md", r"Run 1 \(`quorum-[0-9a-f]+`\)",
           "Run 1 (`quorum-0000000000`)")
