#!/usr/bin/env bash
set -euo pipefail

# Cross-platform helper to pull & expose open models for Quorum's local stand-in consensus.
# Writes .env and prints one eval-able export line to stdout (status messages go to stderr).
# Usage:
#   eval "$(./scripts/start_local_miners.sh ollama)"   # Linux / macOS Ollama (single port, 3 distinct models)
#   eval "$(./scripts/start_local_miners.sh mlx)"      # Apple Silicon macOS with mlx-lm installed

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MODE="${1:-ollama}"
ENV_FILE="$ROOT_DIR/.env"

if [[ "$MODE" == "ollama" ]]; then
  if ! command -v ollama >/dev/null 2>&1; then
    echo "ollama CLI not found. Install from https://ollama.com or run: $0 mlx" >&2
    exit 1
  fi
  echo "Pulling 3 distinct small open models via Ollama..." >&2
  ollama pull qwen2.5:7b >&2
  ollama pull gemma3:4b >&2
  ollama pull qwen3:8b >&2
  QUORUM_LOCAL_BASE_URL="http://127.0.0.1:11434/v1"
  QUORUM_LOCAL_MODEL="qwen3:8b"
  QUORUM_LOCAL_MINERS="http://127.0.0.1:11434/v1|qwen2.5:7b|m1;http://127.0.0.1:11434/v1|gemma3:4b|m2;http://127.0.0.1:11434/v1|qwen3:8b|m3"
elif [[ "$MODE" == "mlx" ]]; then
  if ! command -v mlx_lm.server >/dev/null 2>&1; then
    echo "mlx_lm.server not found. Install via: pip install mlx-lm" >&2
    exit 1
  fi
  M1_MODEL="${QUORUM_M1_MODEL:-mlx-community/Qwen2.5-VL-7B-Instruct-8bit}"
  M2_MODEL="${QUORUM_M2_MODEL:-mlx-community/gemma-4-e4b-it-8bit}"
  M3_MODEL="${QUORUM_M3_MODEL:-mlx-community/Qwen3-8B-4bit}"
  echo "Starting 3 distinct MLX servers on :8082, :8091, :8092 (evidence models)..." >&2
  mlx_lm.server --model "$M1_MODEL" --host 127.0.0.1 --port 8082 > /tmp/quorum-mlx-8082.log 2>&1 &
  mlx_lm.server --model "$M2_MODEL" --host 127.0.0.1 --port 8091 > /tmp/quorum-mlx-8091.log 2>&1 &
  # m3 also serves the agent turns. openminion's closure judge sends no think switch, and Qwen3's hidden
  # reasoning used up the judge's 1200-token budget (no JSON, turn marked unverified). Serve it with thinking off.
  mlx_lm.server --model "$M3_MODEL" --host 127.0.0.1 --port 8092 \
    --chat-template-args '{"enable_thinking":false}' > /tmp/quorum-mlx-8092.log 2>&1 &
  # The coordinator agent runs on m3 (Qwen3): mlx_lm.server returns native OpenAI tool_calls for it,
  # so the parent turn really calls the delegate_cluster_summary handoff.
  QUORUM_LOCAL_BASE_URL="http://127.0.0.1:8092/v1"
  QUORUM_LOCAL_MODEL="$M3_MODEL"
  QUORUM_LOCAL_MINERS="http://127.0.0.1:8082/v1|$M1_MODEL|m1;http://127.0.0.1:8091/v1|$M2_MODEL|m2;http://127.0.0.1:8092/v1|$M3_MODEL|m3"
  # The closure judge must answer with one exact JSON shape; mlx_lm.server cannot enforce a schema.
  # A llama-server judge (grammar-constrained JSON) answers the closure judge behind quorum.judge_router
  # on :8094: it spots the judge call by its forced ClosureJudgment schema and sends every other call to m3.
  if command -v llama-server >/dev/null 2>&1; then
    JUDGE_SRC=(-hf "${QUORUM_JUDGE_HF:-unsloth/Qwen3-30B-A3B-Instruct-2507-GGUF:Q4_K_M}")
    if [[ -n "${QUORUM_JUDGE_GGUF:-}" ]]; then JUDGE_SRC=(-m "$QUORUM_JUDGE_GGUF"); fi
    echo "Starting the closure judge on :8093 and the judge router on :8094..." >&2
    llama-server "${JUDGE_SRC[@]}" --alias quorum-judge --host 127.0.0.1 --port 8093 --jinja -c 32768 -np 2 \
      > /tmp/quorum-judge-8093.log 2>&1 &
    PYTHONPATH="$ROOT_DIR/src${PYTHONPATH:+:$PYTHONPATH}" "${QUORUM_PYTHON:-python3}" -m quorum.judge_router \
      --port 8094 --agent-upstream http://127.0.0.1:8092/v1 --judge-upstream http://127.0.0.1:8093/v1 \
      --judge-model quorum-judge > /tmp/quorum-judge-router-8094.log 2>&1 &
    QUORUM_LOCAL_BASE_URL="http://127.0.0.1:8094/v1"
    OPENMINION_BRAIN_REFLECT_MODEL="quorum-judge"
  else
    echo "llama-server not found (brew install llama.cpp): the closure judge stays on m3 without a JSON grammar." >&2
  fi
  echo "Servers launching in background (logs in /tmp/quorum-*.log). Verify with: quorum probe" >&2
else
  echo "Unknown mode: $MODE (choose 'ollama' or 'mlx')" >&2
  exit 1
fi

# Local servers ignore the key, but OpenMinion `doctor` fails without a non-empty one.
QUORUM_LOCAL_API_KEY="${QUORUM_LOCAL_API_KEY:-local-mlx}"
QUORUM_TOOL_CALL_STRATEGY="${QUORUM_TOOL_CALL_STRATEGY:-native}"
# Empty means OpenMinion keeps the agent model for its closure judge.
OPENMINION_BRAIN_REFLECT_MODEL="${OPENMINION_BRAIN_REFLECT_MODEL:-}"

cat > "$ENV_FILE" <<EOF
QUORUM_LOCAL_API_KEY="$QUORUM_LOCAL_API_KEY"
QUORUM_LOCAL_BASE_URL="$QUORUM_LOCAL_BASE_URL"
QUORUM_LOCAL_MODEL="$QUORUM_LOCAL_MODEL"
QUORUM_LOCAL_MINERS="$QUORUM_LOCAL_MINERS"
QUORUM_TOOL_CALL_STRATEGY="$QUORUM_TOOL_CALL_STRATEGY"
OPENMINION_BRAIN_REFLECT_MODEL="$OPENMINION_BRAIN_REFLECT_MODEL"
EOF
echo "Wrote $ENV_FILE. Run quorum probe or quorum digest directly." >&2
printf 'export QUORUM_LOCAL_API_KEY=%q QUORUM_LOCAL_BASE_URL=%q QUORUM_LOCAL_MODEL=%q QUORUM_LOCAL_MINERS=%q QUORUM_TOOL_CALL_STRATEGY=%q OPENMINION_BRAIN_REFLECT_MODEL=%q\n' \
  "$QUORUM_LOCAL_API_KEY" "$QUORUM_LOCAL_BASE_URL" "$QUORUM_LOCAL_MODEL" "$QUORUM_LOCAL_MINERS" "$QUORUM_TOOL_CALL_STRATEGY" \
  "$OPENMINION_BRAIN_REFLECT_MODEL"
