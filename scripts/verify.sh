#!/usr/bin/env bash
set -euo pipefail

# One-command reproducible setup + deterministic verification + offline replay for Quorum.
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

pick_python() {
  for cand in python3.11 python3.12 python3.13 python3; do
    if command -v "$cand" >/dev/null 2>&1; then
      if "$cand" -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 11) else 1)" >/dev/null 2>&1; then
        echo "$cand"
        return 0
      fi
    fi
  done
  return 1
}

if [[ ! -d .venv ]]; then
  PY_BIN="$(pick_python)" || { echo "Error: Python >= 3.11 required" >&2; exit 1; }
  "$PY_BIN" -m venv .venv
fi
if ! .venv/bin/python -c "import quorum, pytest" >/dev/null 2>&1; then
  if .venv/bin/python -m pip --version >/dev/null 2>&1; then
    [[ -f requirements.lock ]] && .venv/bin/python -m pip install -q -r requirements.lock
    .venv/bin/python -m pip install -q --no-build-isolation -e ".[dev]" || .venv/bin/python -m pip install -q -e ".[dev]"
  elif command -v uv >/dev/null 2>&1; then
    [[ -f requirements.lock ]] && uv pip install --python .venv/bin/python -q -r requirements.lock
    uv pip install --python .venv/bin/python -q -e ".[dev]"
  else
    .venv/bin/python -m ensurepip --upgrade
    [[ -f requirements.lock ]] && .venv/bin/python -m pip install -q -r requirements.lock
    .venv/bin/python -m pip install -q -e ".[dev]"
  fi
fi
# Docs numbers must match the committed evidence (README, STATUS, BUILDING_BLOCKS_TESTED, patch docs).
.venv/bin/python scripts/gen_docs.py --check
PYTEST_LOG="$(mktemp)"
.venv/bin/pytest -q 2>&1 | tee "$PYTEST_LOG"
summary="$(grep -E '^[0-9]+ passed' "$PYTEST_LOG" | tail -1 | sed -E 's/ in [0-9.]+s.*$//')"
rm -f "$PYTEST_LOG"
printf 'pytest -q: %s\ndate: %s\n' "$summary" "$(date -u +%F)" > evidence/verify_run.txt
.venv/bin/quorum replay evidence/run.jsonl --call 7 ${QUORUM_REPLAY_FLAGS:-}
echo "Quorum offline verification complete."
echo "Open docs/index.html to inspect the workbench."
