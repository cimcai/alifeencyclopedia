#!/usr/bin/env bash
# Machine-aware fetch of BFF paper-scale results from Fly.
#
# Each seed runs on its own machine with a persistent (per-machine) rootfs, so
# the result JSON only exists on that specific machine. This script maps
# seed -> machine, and for stopped machines it briefly starts them, copies the
# already-written JSON, then stops them again. The relaunched run only writes
# its own output after ~13h, so the existing file is never clobbered in the
# few seconds we need to read it.
#
# Usage:
#   ./scripts/fly/fetch_all.sh                 # fetch all known seeds
#   SEEDS="42 43" ./scripts/fly/fetch_all.sh   # subset
set -uo pipefail

FLY="${FLY:-$HOME/.fly/bin/flyctl}"
APP="${FLY_APP:-alife-bff-paper}"
OUT_DIR="${OUT_DIR:-data/processed/bff_vectorized}"
PROGRAMS="${PROGRAMS:-131072}"
STEPS="${STEPS:-100000}"
SEEDS="${SEEDS:-42 43 44 45 46}"

# Portable seed -> machine-id map (no bash 4 associative arrays).
machine_for_seed() {
  case "$1" in
    42) echo 185d749b4d5148 ;;
    43) echo 7817661ce74e18 ;;
    44) echo d893e06f001398 ;;
    45) echo 080de39a677de8 ;;
    46) echo 48e7299f425e08 ;;
    *)  echo "" ;;
  esac
}

mkdir -p "$OUT_DIR"

machine_state() {
  $FLY machine status "$1" -a "$APP" 2>/dev/null | awk -F': *' '/^State:/{print $2}'
}

# Try to cat the remote file, retrying while sshd settles after a cold start.
try_fetch() {
  local mid="$1" remote="$2" local_path="$3"
  local attempt
  for attempt in $(seq 1 8); do
    if $FLY ssh console -a "$APP" --machine "$mid" -C "cat ${remote}" >"$local_path" 2>/dev/null \
       && [[ -s "$local_path" ]] && head -c1 "$local_path" | grep -q '{'; then
      return 0
    fi
    sleep 6
  done
  rm -f "$local_path"
  return 1
}

fetch_one() {
  local seed="$1" mid="$2"
  local remote="data/processed/bff_vectorized/paper_scale_fly_${PROGRAMS}_${STEPS}_seed${seed}.json"
  local local_path="${OUT_DIR}/paper_scale_fly_${PROGRAMS}_${STEPS}_seed${seed}.json"

  local started_by_us=0 state
  state="$(machine_state "$mid")"
  echo "==> seed=${seed} machine=${mid} state=${state:-unknown}"

  if [[ "$state" != "started" ]]; then
    echo "    starting machine..."
    $FLY machine start "$mid" -a "$APP" >/dev/null 2>&1
    started_by_us=1
    local i
    for i in $(seq 1 40); do
      sleep 3
      [[ "$(machine_state "$mid")" == "started" ]] && break
    done
    sleep 10  # allow sshd + fly proxy to come up
  fi

  if try_fetch "$mid" "$remote" "$local_path"; then
    echo "    saved ${local_path} ($(wc -c <"$local_path" | tr -d ' ') bytes)"
  else
    echo "    FAILED to read ${remote}"
  fi

  if [[ "$started_by_us" == "1" ]]; then
    echo "    stopping machine..."
    $FLY machine stop "$mid" -a "$APP" >/dev/null 2>&1
  fi
}

for seed in $SEEDS; do
  mid="$(machine_for_seed "$seed")"
  if [[ -z "$mid" ]]; then
    echo "==> seed=${seed}: no machine mapping, skipping"
    continue
  fi
  fetch_one "$seed" "$mid"
done

echo ""
echo "Local results:"
ls -la "$OUT_DIR"/paper_scale_fly_*.json 2>/dev/null || echo "  (none yet)"
