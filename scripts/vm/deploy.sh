#!/usr/bin/env bash
# Sync repo to a Linux VM and start the paper-scale BFF run.
#
# Usage:
#   SSH_HOST=user@203.0.113.10 ./scripts/vm/deploy.sh
#
# Optional env:
#   REMOTE_DIR=/home/ubuntu/alifeencylopedia
#   PROGRAMS=131072  STEPS=100000  SEED=42
#   SSH_OPTS="-i ~/.ssh/my_key.pem"
set -euo pipefail

SSH_HOST="${SSH_HOST:?Set SSH_HOST=user@your.vm.ip}"
REMOTE_DIR="${REMOTE_DIR:-~/alifeencylopedia}"
PROGRAMS="${PROGRAMS:-131072}"
STEPS="${STEPS:-100000}"
SEED="${SEED:-42}"
SSH_OPTS="${SSH_OPTS:-}"

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"

RSYNC_SSH=(ssh)
if [[ -n "${SSH_OPTS}" ]]; then
  # shellcheck disable=SC2206
  RSYNC_SSH+=( ${SSH_OPTS} )
fi

echo "==> Syncing to ${SSH_HOST}:${REMOTE_DIR}"
rsync -avz --delete -e "${RSYNC_SSH[*]}" \
  --exclude venv \
  --exclude .git \
  --exclude __pycache__ \
  --exclude .DS_Store \
  --exclude 'data/raw/*' \
  --exclude 'data/processed/*' \
  ./ "${SSH_HOST}:${REMOTE_DIR}/"

echo "==> Remote setup (venv + deps)"
ssh ${SSH_OPTS:+"$SSH_OPTS"} "$SSH_HOST" "bash ${REMOTE_DIR}/scripts/vm/remote_setup.sh"

echo "==> Starting paper-scale run (PROGRAMS=${PROGRAMS} STEPS=${STEPS} SEED=${SEED})"
ssh ${SSH_OPTS:+"$SSH_OPTS"} "$SSH_HOST" \
  "PROGRAMS=${PROGRAMS} STEPS=${STEPS} SEED=${SEED} bash '${REMOTE_DIR}/scripts/vm/run_paper_scale.sh'"

echo ""
echo "Deploy complete. Monitor with:"
echo "  ssh ${SSH_HOST} 'tail -f ${REMOTE_DIR}/data/processed/bff_vectorized/paper_scale_${PROGRAMS}_${STEPS}_seed${SEED}.log'"
echo "  ssh ${SSH_HOST} 'tmux attach -t bff-paper-scale'"
