#!/usr/bin/env bash
# Build (optional) and launch paper-scale BFF jobs on Fly Machines.
#
# Parallel seeds:
#   SEEDS="42 43 44 45 46" ./scripts/fly/deploy_and_run.sh
#
# Reuse existing image:
#   SKIP_BUILD=1 SEEDS="42 43 44 45 46" ./scripts/fly/deploy_and_run.sh
#
# Optional env: FLY_APP, FLY_REGION, PROGRAMS, STEPS, VM_MEMORY, VM_SIZE
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"

FLY="${FLY:-$HOME/.fly/bin/flyctl}"
APP="${FLY_APP:-alife-bff-paper}"
REGION="${FLY_REGION:-iad}"
PROGRAMS="${PROGRAMS:-131072}"
STEPS="${STEPS:-100000}"
SEEDS="${SEEDS:-42}"
VM_MEMORY="${VM_MEMORY:-8192}"
VM_SIZE="${VM_SIZE:-shared-cpu-4x}"
SKIP_BUILD="${SKIP_BUILD:-0}"

if [[ ! -x "$FLY" ]]; then
  echo "flyctl not found. Install: https://fly.io/docs/hands-on/install-flyctl/"
  exit 1
fi

read -r -a SEED_ARR <<< "$SEEDS"

echo "==> Fly user: $($FLY auth whoami)"
echo "==> App: $APP  region: $REGION"
echo "==> programs=$PROGRAMS steps=$STEPS  seeds=[${SEED_ARR[*]}]"
echo "==> VM: $VM_SIZE ${VM_MEMORY}MB (per-step metrics off — avoids OOM at 131k)"

if ! $FLY apps list --json | python3 -c "import json,sys; apps={a['Name'] for a in json.load(sys.stdin)}; sys.exit(0 if '${APP}' in apps else 1)"; then
  echo "==> Creating Fly app: $APP"
  $FLY apps create "$APP" --org personal
fi

if [[ "$SKIP_BUILD" != "1" ]]; then
  echo "==> Building and pushing image"
  BUILD_LOG="$(mktemp)"
  $FLY deploy --build-only --push --app "$APP" --ha=false --yes 2>&1 | tee "$BUILD_LOG"
  TAG="$(grep -oE 'deployment-[A-Z0-9]+' "$BUILD_LOG" | tail -1)"
  rm -f "$BUILD_LOG"
fi

if [[ -z "${TAG:-}" ]]; then
  TAG="$($FLY image show -a "$APP" 2>/dev/null | grep -oE 'deployment-[A-Z0-9]+' | head -1)"
fi
if [[ -z "${TAG:-}" ]]; then
  echo "ERROR: no deployment image tag found for $APP"
  exit 1
fi
IMAGE="registry.fly.io/${APP}:${TAG}"
echo "==> Image: $IMAGE"

launch_seed() {
  local seed="$1"
  local output="data/processed/bff_vectorized/paper_scale_fly_${PROGRAMS}_${STEPS}_seed${seed}.json"
  echo "==> Launching seed=${seed}"
  $FLY machine run "$IMAGE" \
    --app "$APP" \
    --region "$REGION" \
    --vm-size "$VM_SIZE" \
    --vm-memory "$VM_MEMORY" \
    --restart no \
    --env "BFF_SEED=${seed}" \
    --env "BFF_OUTPUT=${output}" \
    --env "BFF_PROGRAMS=${PROGRAMS}" \
    --env "BFF_STEPS=${STEPS}" \
    --detach
}

# Launch sequentially with a short delay: parallel `machine run` against a
# freshly pushed image triggers registry 404 races on Fly.
for seed in "${SEED_ARR[@]}"; do
  launch_seed "$seed"
  sleep 5
done

echo ""
echo "Launched ${#SEED_ARR[@]} machine(s). Monitor:"
echo "  $FLY machine list -a $APP"
echo "  $FLY logs -a $APP"
echo ""
echo "Fetch results:"
echo "  SEEDS=\"${SEEDS}\" ./scripts/fly/fetch_results.sh"
