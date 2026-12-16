#!/bin/bash
# Quorum live demo: the same 3 local MLX miners as scripts/start_local_miners.sh mlx, on their own ports
# (8481-8483) so a hackathon run on 8082/8091/8092 never collides with the demo. Runs under launchd
# (ai.thatched.quorum-livedemo-miners): when one miner dies this script stops the other two (exact pids)
# and exits, and launchd starts all three again.
set -u
MLX=/opt/homebrew/bin/mlx_lm.server
LOG_DIR="$HOME/.workflow/logs"
export HF_HUB_OFFLINE=1  # models are cached; never block a restart on the network
M1="${QUORUM_M1_MODEL:-mlx-community/Qwen2.5-VL-7B-Instruct-8bit}"
M2="${QUORUM_M2_MODEL:-mlx-community/gemma-4-e4b-it-8bit}"
M3="${QUORUM_M3_MODEL:-mlx-community/Qwen3-8B-4bit}"

pids=()
"$MLX" --model "$M1" --host 127.0.0.1 --port 8481 >>"$LOG_DIR/quorum-livedemo-m1.log" 2>&1 &
pids+=($!)
"$MLX" --model "$M2" --host 127.0.0.1 --port 8482 >>"$LOG_DIR/quorum-livedemo-m2.log" 2>&1 &
pids+=($!)
"$MLX" --model "$M3" --host 127.0.0.1 --port 8483 \
  --chat-template-args '{"enable_thinking":false}' >>"$LOG_DIR/quorum-livedemo-m3.log" 2>&1 &
pids+=($!)
echo "$(date -u +%FT%TZ) miners started pids=${pids[*]}"

stop_all() { kill "${pids[@]}" 2>/dev/null; wait 2>/dev/null; }
trap 'stop_all; exit 0' TERM INT

# macOS bash 3.2 has no `wait -n`: poll the three pids.
while :; do
  for p in "${pids[@]}"; do
    if ! kill -0 "$p" 2>/dev/null; then
      echo "$(date -u +%FT%TZ) miner pid $p exited; stopping the rest so launchd restarts all three"
      stop_all
      exit 1
    fi
  done
  sleep 10
done
