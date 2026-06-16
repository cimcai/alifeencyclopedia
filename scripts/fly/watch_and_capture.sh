#!/usr/bin/env bash
# Poll Fly logs and capture each run's RESULT_JSON line the moment it appears,
# writing it to a per-seed file. This is robust to (a) the ephemeral machine
# filesystem (we never need to read files off the machines) and (b) log
# rotation (we poll frequently enough to catch the line before it scrolls off).
#
# The runner prints:  RESULT_JSON {"...":..., "seed":N, ...}
# so the seed is parsed from the JSON itself; no seed->machine mapping needed.
#
# Usage:
#   SEEDS="47 48 49 50 51" ./scripts/fly/watch_and_capture.sh
#
# Optional env:
#   FLY_APP, OUT_DIR, PROGRAMS, STEPS, POLL_SEC (default 120),
#   MAX_HOURS (default 20), NOTIFY_EMAIL (if set, emailed on completion via `mail`)
set -uo pipefail

FLY="${FLY:-$HOME/.fly/bin/flyctl}"
APP="${FLY_APP:-alife-bff-paper}"
OUT_DIR="${OUT_DIR:-data/processed/bff_vectorized}"
PROGRAMS="${PROGRAMS:-131072}"
STEPS="${STEPS:-100000}"
SEEDS="${SEEDS:-47 48 49 50 51}"
POLL_SEC="${POLL_SEC:-120}"
MAX_HOURS="${MAX_HOURS:-20}"
NOTIFY_EMAIL="${NOTIFY_EMAIL:-}"

mkdir -p "$OUT_DIR"
LOGFILE="$OUT_DIR/.watch_capture.log"
deadline=$(( $(date +%s) + MAX_HOURS * 3600 ))

log() { echo "[$(date -u +%H:%M:%S)] $*" | tee -a "$LOGFILE"; }

remaining_seeds() {
  local out=""
  for s in $SEEDS; do
    [[ -s "${OUT_DIR}/paper_scale_fly_${PROGRAMS}_${STEPS}_seed${s}.json" ]] || out+="$s "
  done
  echo "$out"
}

log "watching app=$APP seeds=[$SEEDS] poll=${POLL_SEC}s"

while :; do
  rem="$(remaining_seeds)"
  if [[ -z "${rem// /}" ]]; then
    log "all seeds captured: $SEEDS"
    break
  fi

  # Grab a recent slice of logs and extract any RESULT_JSON lines.
  logs="$($FLY logs -a "$APP" --no-tail 2>/dev/null | sed 's/\x1b\[[0-9;]*m//g')"
  while IFS= read -r jsonpart; do
    [[ -z "$jsonpart" ]] && continue
    seed="$(printf '%s' "$jsonpart" | python3 -c "import json,sys
try:
    d=json.loads(sys.stdin.read())
    print(d.get('seed',''))
except Exception:
    pass" 2>/dev/null)"
    [[ -z "$seed" ]] && continue
    dest="${OUT_DIR}/paper_scale_fly_${PROGRAMS}_${STEPS}_seed${seed}.json"
    if [[ ! -s "$dest" ]]; then
      printf '%s\n' "$jsonpart" | python3 -m json.tool >"$dest" 2>/dev/null \
        && log "captured seed=$seed -> $dest" \
        || rm -f "$dest"
    fi
  done < <(printf '%s\n' "$logs" | grep -oE 'RESULT_JSON \{.*\}$' | sed 's/^RESULT_JSON //')

  if [[ $(date +%s) -ge $deadline ]]; then
    log "deadline reached (${MAX_HOURS}h); still missing: $(remaining_seeds)"
    break
  fi
  sleep "$POLL_SEC"
done

echo ""
log "final captured files:"
ls -la "$OUT_DIR"/paper_scale_fly_*.json 2>/dev/null | tee -a "$LOGFILE"

missing="$(remaining_seeds)"
SUBJECT="BFF paper-scale: seeds [$SEEDS] done"
BODY="App: $APP
Seeds requested: $SEEDS
Missing (not captured): ${missing:-none}

Results:
$(for s in $SEEDS; do f="${OUT_DIR}/paper_scale_fly_${PROGRAMS}_${STEPS}_seed${s}.json"; if [[ -s "$f" ]]; then echo "seed $s: $(python3 -c "import json;d=json.load(open('$f'));print('HOE=%.4f reliable=%s elapsed=%.0fs'%(d['final_high_order_entropy'],d['high_order_entropy_reliable'],d['elapsed_sec']))" 2>/dev/null)"; else echo "seed $s: MISSING"; fi; done)
"

if [[ -n "$NOTIFY_EMAIL" ]]; then
  if printf '%s\n' "$BODY" | mail -s "$SUBJECT" "$NOTIFY_EMAIL" 2>>"$LOGFILE"; then
    log "emailed $NOTIFY_EMAIL"
  else
    log "email failed (is 'mail'/MTA configured?); summary below"
  fi
fi

printf '\n===== SUMMARY =====\n%s\n' "$BODY" | tee -a "$LOGFILE"
