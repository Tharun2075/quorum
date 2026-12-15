"""docs/patches/upstream/quorum-fixes.patch: one bundle, clean on the pinned SDK, fixes every filed bug.

The installed openminion 0.1.26 package is copied into a temp dir (the installed
package is never modified), `git apply --check` must pass, then the bundle is
applied and tests/test_upstream_issues.py runs against the patched copy. Those
tests assert each bug as it is on 0.1.26, so with the bundle every one must fail.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "docs" / "patches" / "upstream" / "quorum-fixes.patch"
PINNED = "0.1.26"


def _patched_copy(tmp_path: Path) -> Path:
    import openminion

    assert openminion.__version__ == PINNED, openminion.__version__
    src = tmp_path / "src"
    src.mkdir()
    shutil.copytree(Path(openminion.__file__).parent, src / "openminion",
                    ignore=shutil.ignore_patterns("__pycache__"))
    check = subprocess.run(["git", "apply", "--check", "-v", str(BUNDLE)], cwd=tmp_path,
                           capture_output=True, text=True)
    assert check.returncode == 0, check.stderr
    subprocess.run(["git", "apply", str(BUNDLE)], cwd=tmp_path, check=True)
    return src


@pytest.mark.skipif(shutil.which("git") is None, reason="git not installed")
def test_bundle_applies_clean_to_pinned_sdk_and_fixes_every_filed_bug(tmp_path: Path) -> None:
    src = _patched_copy(tmp_path)
    env = {**os.environ, "PYTHONPATH": str(src), "PYTHONDONTWRITEBYTECODE": "1"}
    # Sanity: the subprocess really imports the patched copy.
    where = subprocess.run([sys.executable, "-c", "import openminion; print(openminion.__file__)"],
                           env=env, capture_output=True, text=True, check=True).stdout
    assert where.startswith(str(src)), where
    run = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-k", "test_issue_",
         str(ROOT / "tests" / "test_upstream_issues.py")],
        cwd=ROOT, env=env, capture_output=True, text=True)
    tail = run.stdout.strip().splitlines()[-1]
    bug_tests = len(re.findall(r"^def test_issue_", (ROOT / "tests" / "test_upstream_issues.py").read_text(), re.M))
    assert re.search(rf"\b{bug_tests} failed\b", tail) and "passed" not in tail, tail


@pytest.mark.skipif(shutil.which("git") is None, reason="git not installed")
def test_1151_cases_fail_on_pristine_sdk_and_pass_with_the_bundle(tmp_path: Path) -> None:
    """The two grant-expiry cases flip (fail on 0.1.26, pass patched); the scope-control case passes in both."""
    import openminion

    cases = str(ROOT / "tests" / "issue_1151_cases.py")
    pristine = Path(openminion.__file__).parent.parent
    patched = _patched_copy(tmp_path)

    def run(sdk: Path) -> str:
        env = {**os.environ, "PYTHONPATH": str(sdk), "PYTHONDONTWRITEBYTECODE": "1"}
        return subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", cases],
                              cwd=ROOT, env=env, capture_output=True, text=True).stdout.strip().splitlines()[-1]

    assert re.search(r"\b2 failed\b.*\b1 passed\b", run(pristine)), run(pristine)
    tail = run(patched)
    assert "3 passed" in tail and "failed" not in tail, tail


def test_bundle_covers_every_filed_issue() -> None:
    text = BUNDLE.read_text()
    for path in ("tools/decorator.py", "portability/bundle.py", "config/providers.py",
                 "api/core/bootstrap.py", "registry_toolspec.py", "portability/merger.py",
                 "portability/service.py", "api/agent.py", "api/handoff.py",
                 "brain/runtime/context.py"):
        assert f"+++ b/src/openminion/{path}" in text or path in text, path
    readme = (BUNDLE.parent / "README.md").read_text()
    for issue in (1131, 1132, 1133, 1134, 1137, 1138, 1150, 1151, 1152):
        assert f"#{issue}" in readme
    assert "git apply" in readme
