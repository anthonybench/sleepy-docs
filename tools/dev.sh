#!/bin/zsh

# Run SleepyDocs locally
#
# Serves a library folder on http://localhost:8734 with live reload of the
# library (not the code). Defaults to the bundled examples/library; the cache
# goes to _ephemeral/cache.
#
# Usage:
#     ./tools/dev.sh [library_dir]

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
LIBRARY_DIR="${1:-${ROOT_DIR}/examples/library}"
CACHE_DIR="${ROOT_DIR}/_ephemeral/cache"

export SLEEPYDOCS_LIBRARY="${LIBRARY_DIR}"
export SLEEPYDOCS_CACHE="${CACHE_DIR}"
export SLEEPYDOCS_PORT="${SLEEPYDOCS_PORT:-8734}"

cd "${ROOT_DIR}"
uv run sleepydocs
