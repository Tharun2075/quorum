#!/bin/bash
# Copy the live demo to ~/.workflow/sites/quorum-livedemo and render its launchd plists there.
# launchd jobs may not read ~/Desktop (macOS privacy, exit 126 "Operation not permitted"), so the
# services always run from this copy. Re-run after every change, then kickstart the two services.
set -eu
SRC="$(cd "$(dirname "$0")/.." && pwd)"
DEST="${QUORUM_DEMO_HOME:-$HOME/.workflow/sites/quorum-livedemo}"
mkdir -p "$DEST/docs" "$DEST/evidence"
rsync -a --delete --exclude __pycache__ "$SRC/src/" "$DEST/src/"
rsync -a --delete --exclude __pycache__ --exclude launchd "$SRC/livedemo/" "$DEST/livedemo/"
cp "$SRC/docs/quorum-mark.svg" "$SRC/docs/quorum-mark-dark.svg" "$DEST/docs/"
cp "$SRC/evidence/issues_snapshot.json" "$DEST/evidence/"
[ -x "$DEST/.venv/bin/python" ] || uv venv -q --python 3.11 "$DEST/.venv"
uv pip install -q --python "$DEST/.venv/bin/python" "openminion==0.1.26" "httpx>=0.27" "pydantic>=2,<3"
for p in "$SRC"/livedemo/launchd/*.plist; do
  sed "s#__DEST__#$DEST#g" "$p" > "$HOME/Library/LaunchAgents/$(basename "$p")"
done
echo "deployed to $DEST"
