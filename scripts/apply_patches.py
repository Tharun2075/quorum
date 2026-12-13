#!/usr/bin/env python3
"""Prove docs/patches/openminion-0.1.26-fixes.patch fixes all five SDK findings.

One command for a judge:

    python scripts/apply_patches.py

It copies the installed openminion 0.1.26 package into a fresh temp dir,
applies the patch there (the installed package is never modified), then runs
one check per finding in a subprocess that imports the patched copy and prints
PASS/FAIL. Finding numbers match BUILDING_BLOCKS_TESTED.md.
Exit 0 only if the patch applies cleanly and all five checks pass.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATCH = ROOT / "docs" / "patches" / "openminion-0.1.26-fixes.patch"
EXPECTED_VERSION = "0.1.26"

# Runs inside the patched copy. Each check prints "PASS F<n> ..." or "FAIL F<n> ...".
CHECKS = r'''
import sys
from types import SimpleNamespace
from unittest.mock import MagicMock

import openminion
from openminion.base.config import OpenMinionConfig
from openminion.modules.llm.providers.cortensor.adapter import CortensorProvider
from openminion.services.health.probes import probe_provider_session
from openminion.services.runtime.ingress.types import RuntimeTurnHandle
from openminion import APIRuntime

assert openminion.__file__.startswith(sys.argv[1]), openminion.__file__
p = CortensorProvider()
results = []

def check(n, title, got, want):
    ok = got == want
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'} F{n} {title}: got={got!r} want={want!r}")

check(1, "explicit /api/v1 path kept",
      p._normalize_cortensor_base_url("https://router.example.org/api/v1/delegate"),
      "https://router.example.org/api/v1/delegate")
check(2, "openai_chat URL is /v1/chat/completions",
      p._resolve_openai_chat_url("http://127.0.0.1:8080/api/v2/completions"),
      "http://127.0.0.1:8080/v1/chat/completions")
h = MagicMock(); h.stream.return_value = iter([])
list(RuntimeTurnHandle(request=SimpleNamespace(), handle=h, timeout_s=15.0).stream())
check(3, "stream() uses default timeout_s",
      h.stream.call_args.kwargs.get("timeout_s"), 15.0)
cfg = OpenMinionConfig()
probe = probe_provider_session(cfg, "cortensor")
check(4, "session_id default 0 and probe not ok",
      (cfg.providers.cortensor.session_id, probe is not None and probe.status != "ok"),
      (0, True))
check(5, "APIRuntime is a context manager",
      (hasattr(APIRuntime, "__enter__"), hasattr(APIRuntime, "__exit__")), (True, True))
sys.exit(0 if all(results) and len(results) == 5 else 1)
'''


def installed_openminion() -> Path:
    import importlib.metadata as md

    version = md.version("openminion")
    if version != EXPECTED_VERSION:
        sys.exit(f"FAIL openminion {version} installed, patch targets {EXPECTED_VERSION}")
    import openminion

    return Path(openminion.__file__).resolve().parent


def main() -> int:
    src = installed_openminion()
    tmp = Path(tempfile.mkdtemp(prefix="om-patch-")).resolve()
    try:
        dst = tmp / "openminion"
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__"))
        # Patch paths are a/src/openminion/<file>; -p3 makes them relative to dst.
        applied = subprocess.run(
            ["patch", "-p3", "--forward", "--batch", "-d", str(dst), "-i", str(PATCH)],
            capture_output=True,
            text=True,
        )
        if applied.returncode != 0:
            print(applied.stdout + applied.stderr)
            print("FAIL patch did not apply cleanly")
            return 1
        print(f"patch applied to copy of {src} ({EXPECTED_VERSION})", flush=True)
        env = dict(os.environ, PYTHONPATH=str(tmp), PYTHONDONTWRITEBYTECODE="1")
        run = subprocess.run([sys.executable, "-c", CHECKS, str(tmp)], env=env, cwd=tmp)
        print("ALL 5 FINDINGS FIXED" if run.returncode == 0 else "SOME FINDINGS NOT FIXED")
        return run.returncode
    finally:
        shutil.rmtree(tmp)


if __name__ == "__main__":
    raise SystemExit(main())
