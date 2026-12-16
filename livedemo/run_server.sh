#!/bin/bash
# launchd entry for ai.thatched.quorum-livedemo (web wrapper on 127.0.0.1:8480, reached only via the
# Cloudflare tunnel). The Portal key is read from the keychain into this process's env only: never
# echoed, logged or passed on a command line. secret-get hangs under launchd, so `security` is used.
set -u
DEST="$(cd "$(dirname "$0")/.." && pwd)"
export PYTHONPATH="$DEST/src" HF_HUB_OFFLINE=1 QUORUM_BACKEND=local
export QUORUM_LOCAL_MINERS="http://127.0.0.1:8481/v1|mlx-community/Qwen2.5-VL-7B-Instruct-8bit|m1;http://127.0.0.1:8482/v1|mlx-community/gemma-4-e4b-it-8bit|m2;http://127.0.0.1:8483/v1|mlx-community/Qwen3-8B-4bit|m3"
if [ ! -e "$HOME/.workflow/state/QUORUM-LIVEDEMO-PORTAL-OFF" ]; then
  key="$(security find-generic-password -s cortensor-portal-apikey -a tharunreddy2075 -w 2>/dev/null || true)"
  if [ -n "$key" ]; then export CORTENSOR_PORTAL_API_KEY="$key" CORTENSOR_PORTAL_TIMEOUT_S=60; fi
  unset key
fi
exec "$DEST/.venv/bin/python" "$DEST/livedemo/server.py"
