#!/bin/zsh

# Vendor a local sleepyconvert
#
# Builds a wheel from a local checkout of sleepyconvert into vendor/, where the
# Docker build installs it before SleepyDocs. Use it to test against convert
# changes that are not on PyPI yet; delete vendor/*.whl to go back to PyPI.
#
# Usage:
#     ./tools/vendor_convert.sh [path/to/convert]

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
CONVERT_DIR="${1:-${ROOT_DIR}/../convert}"
VENDOR_DIR="${ROOT_DIR}/vendor"

rm -f "${VENDOR_DIR}"/*.whl(N)
uv build --wheel --out-dir "${VENDOR_DIR}" "${CONVERT_DIR}"
rm -f "${VENDOR_DIR}/.gitignore"
ls "${VENDOR_DIR}"/*.whl
