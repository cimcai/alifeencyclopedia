#!/usr/bin/env bash
# Run ON the VM after code is synced. Creates venv and installs dependencies.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"

if ! command -v python3 >/dev/null 2>&1; then
  echo "python3 not found; install Python 3.10+ on the VM first."
  exit 1
fi

if [[ ! -d venv ]]; then
  python3 -m venv venv
fi

# shellcheck disable=SC1091
source venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt

echo "Remote setup complete: $(python -V), numba=$(python -c 'import numba; print(numba.__version__)')"
