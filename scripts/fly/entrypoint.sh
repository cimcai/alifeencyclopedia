#!/usr/bin/env bash
set -euo pipefail
exec python -u run_bff_vectorized.py \
  --programs "${BFF_PROGRAMS:-131072}" \
  --steps "${BFF_STEPS:-100000}" \
  --seed "${BFF_SEED:?BFF_SEED required}" \
  --output "${BFF_OUTPUT:?BFF_OUTPUT required}"
