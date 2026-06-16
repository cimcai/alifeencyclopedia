#!/usr/bin/env bash
# Run ON the VM (or via deploy.sh). Starts the paper-scale job in tmux.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"

PROGRAMS="${PROGRAMS:-131072}"
STEPS="${STEPS:-100000}"
SEED="${SEED:-42}"
SESSION="${TMUX_SESSION:-bff-paper-scale}"
LOG_DIR="${LOG_DIR:-data/processed/bff_vectorized}"
OUTPUT="${OUTPUT:-${LOG_DIR}/paper_scale_${PROGRAMS}_${STEPS}_seed${SEED}.json}"
LOG_FILE="${LOG_FILE:-${LOG_DIR}/paper_scale_${PROGRAMS}_${STEPS}_seed${SEED}.log}"

mkdir -p "$LOG_DIR"

# shellcheck disable=SC1091
source venv/bin/activate

CMD="python -u run_bff_vectorized.py \
  --programs ${PROGRAMS} \
  --steps ${STEPS} \
  --seed ${SEED} \
  --metrics \
  --output ${OUTPUT}"

if command -v tmux >/dev/null 2>&1; then
  if tmux has-session -t "$SESSION" 2>/dev/null; then
    echo "tmux session '$SESSION' already exists."
    echo "  attach: tmux attach -t $SESSION"
    echo "  logs:   tail -f $LOG_FILE"
    exit 0
  fi
  tmux new-session -d -s "$SESSION" "cd '$ROOT' && $CMD 2>&1 | tee '$LOG_FILE'"
  echo "Started in tmux session: $SESSION"
  echo "  attach: tmux attach -t $SESSION"
  echo "  logs:   tail -f $LOG_FILE"
  echo "  output: $OUTPUT"
else
  echo "tmux not found; running in foreground (nohup fallback)."
  nohup bash -c "$CMD" >"$LOG_FILE" 2>&1 &
  echo "PID $!  logs: tail -f $LOG_FILE"
fi
