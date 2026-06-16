#!/usr/bin/env bash
# Download BFF run summaries from Fly machines to local data/processed/bff_vectorized/
#
# Usage:
#   SEEDS="42 43 44 45 46" ./scripts/fly/fetch_results.sh
set -euo pipefail

FLY="${FLY:-$HOME/.fly/bin/flyctl}"
APP="${FLY_APP:-alife-bff-paper}"
PROGRAMS="${PROGRAMS:-131072}"
STEPS="${STEPS:-100000}"
SEEDS="${SEEDS:-42}"
OUT_DIR="${OUT_DIR:-data/processed/bff_vectorized}"

mkdir -p "$OUT_DIR"

for seed in $SEEDS; do
  remote="data/processed/bff_vectorized/paper_scale_fly_${PROGRAMS}_${STEPS}_seed${seed}.json"
  local="${OUT_DIR}/paper_scale_fly_${PROGRAMS}_${STEPS}_seed${seed}.json"
  echo "==> seed=${seed}"
  if $FLY ssh console -a "$APP" -C "cat ${remote}" >"$local" 2>/dev/null; then
    echo "    saved $local"
  else
    echo "    not ready yet (machine may still be running)"
    rm -f "$local"
  fi
done
