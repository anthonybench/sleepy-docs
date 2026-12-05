#!/bin/zsh

# Run the test suite
#
# Runs pytest for SleepyDocs. Extra arguments are passed through to pytest.
#
# Usage:
#     ./tools/test.sh [pytest args]

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"

cd "${ROOT_DIR}"
uv run pytest "$@"
